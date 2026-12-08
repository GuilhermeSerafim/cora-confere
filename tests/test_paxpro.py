from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from paxpro_demo.modelos import Confirmacao, Hospedagem, Pessoa

import pytest
from playwright.sync_api import sync_playwright

from paxpro_demo.paxpro import PaxPro, PaxProErro


@pytest.fixture
def pagina_teste():
    with sync_playwright() as driver:
        browser = driver.chromium.launch()
        page = browser.new_page()
        conteudo = Path(__file__).with_name("fixtures").joinpath("paxpro.html").read_text(encoding="utf-8-sig")
        page.route("https://fixture.test/**", lambda rota: rota.fulfill(body=conteudo, content_type="text/html"))
        page.goto("https://fixture.test/sale/home/")
        yield page
        browser.close()


def test_busca_distingue_cartoes_de_carregamento(pagina_teste):
    pax = PaxPro(pagina_teste, "AGÊNCIA TESTE", origem="https://fixture.test")
    fichas = pax.buscar("TESTE-PRESENTE")
    assert [f.numero for f in fichas] == ["999"]
    assert pax.buscar("TESTE-AUSENTE") == []
    ficha = pax.ler("999")
    assert ficha.numero == "999"
    assert (ficha.posicao_item, ficha.id_viajante, ficha.id_contato) == ("1", "456", "789")
    assert ficha.dados.itens[0].localizador == "TESTE-PRESENTE"
    assert pagina_teste.evaluate("window.gravacoes") == 0

def preparar_pagina(pagina, modo):
    pagina.evaluate("m => sessionStorage.setItem('modo',m)", modo)
    pagina.reload()
    return PaxPro(pagina, "AGÊNCIA TESTE", origem="https://fixture.test", timeout=3000)


def confirmacao():
    return Confirmacao(
        itens=[Hospedagem(
            fornecedor="Operadora Teste", hotel="Hotel Um", categoria="Standard", regime="Café",
            acomodacao="Double", localizador="TESTE-NOVA", emissao=date(2026, 12, 8),
            entrada=date(2027, 1, 10), saida=date(2027, 1, 13),
            viajantes=[Pessoa(nome="Ana", sobrenome="Teste")], tarifa_centavos=84000,
        )],
        comprador=Pessoa(nome="Comprador", sobrenome="Fictício"),
    )


def test_agencia_divergente_interrompe(pagina_teste):
    pax = PaxPro(pagina_teste, "OUTRA", origem="https://fixture.test")
    with pytest.raises(PaxProErro, match="Agência"):
        pax.buscar("TESTE-PRESENTE")
    assert pagina_teste.locator("article.modal-screen").is_hidden()


def test_busca_inconclusiva(pagina_teste):
    pax = preparar_pagina(pagina_teste, "inconclusiva")
    pax.timeout = 700
    with pytest.raises(PaxProErro, match="inconclusiva"):
        pax.buscar("TESTE-AUSENTE")


def test_preparar_rele_valores_e_descarta(pagina_teste):
    pax = preparar_pagina(pagina_teste, "normal")
    revisao = pax.preparar(confirmacao())
    assert revisao.pendencias == []
    assert revisao.diarias == 3
    assert revisao.dados.itens[0].viajantes[0].nome == "Ana"
    assert revisao.comprador_exibido == "Comprador Fictício"
    assert revisao.bruto_centavos == revisao.liquido_centavos == 84000
    assert revisao.titulo == "TESTE TESTE-NOVA"
    pax.descartar()
    assert pagina_teste.url.endswith("/sale/home/")
    assert pagina_teste.evaluate("window.gravacoes") == 0


@pytest.mark.parametrize(("cenario", "pendentes"), [
    ("homonimos", {"hotel"}),
    ("multiplicada", {"totais"}),
    ("saida_copiada", {"saida", "diarias"}),
])
def test_divergencias_ficam_na_revisao(pagina_teste, cenario, pendentes):
    pax = preparar_pagina(pagina_teste, cenario)
    revisao = pax.preparar(confirmacao())
    assert pendentes <= set(revisao.pendencias)
    if cenario == "homonimos":
        assert revisao.ambiguidades["hotel"] == ["Hotel Um", "Hotel Um"]
    if cenario == "saida_copiada":
        assert revisao.dados.itens[0].saida == revisao.dados.itens[0].entrada
    assert pagina_teste.evaluate("window.gravacoes") == 0


def test_comprador_sem_cadastro_nunca_vira_hospede(pagina_teste):
    pax = preparar_pagina(pagina_teste, "normal")
    dados = confirmacao()
    dados.comprador = Pessoa(nome="Bia", sobrenome="Ausente")
    revisao = pax.preparar(dados)
    assert "comprador" in revisao.pendencias
    assert not revisao.comprador_exibido
    assert revisao.dados.itens[0].viajantes == dados.itens[0].viajantes
    assert pagina_teste.evaluate("window.gravacoes") == 0


@pytest.mark.parametrize("indicado", [True, False])
def test_primeiro_viajante_eh_proposta_ate_aprovacao(pagina_teste, indicado):
    pax = preparar_pagina(pagina_teste, "normal")
    dados = confirmacao()
    hospede = dados.itens[0].viajantes[0]
    dados.comprador = hospede if indicado else None
    revisao = pax.preparar(dados)
    assert revisao.comprador_exibido == ""
    assert revisao.dados.comprador is None
    assert revisao.comprador_apos_gravar == hospede
    assert ("comprador" in revisao.pendencias) == (not indicado)
    assert pagina_teste.evaluate("window.gravacoes") == 0


@pytest.mark.parametrize(("modo", "expirar_prefixo", "esperado"), [
    ("normal", False, "Hotel Um"),
    ("normal", True, None),
    ("homonimos", False, None),
])
def test_hotel_expirado_tenta_prefixo_uma_vez(pagina_teste, modo, expirar_prefixo, esperado):
    pax = preparar_pagina(pagina_teste, modo)
    pagina_teste.set_default_timeout(900)
    consultas = []

    def responder(rota):
        termo = parse_qs(urlsplit(rota.request.url).query)["text"][0]
        consultas.append(termo)
        if termo == "Hotel Um" or expirar_prefixo:
            rota.abort()
        else:
            rota.fulfill(body="[]", content_type="application/json")

    pagina_teste.route("**/cadastro/providerService?*", responder)
    revisao = pax.preparar(confirmacao())
    assert consultas == ["Hotel Um", "Hotel"]
    assert revisao.dados.itens[0].hotel == esperado
    assert ("hotel" in revisao.pendencias) == (esperado is None)
    if modo == "homonimos":
        assert revisao.ambiguidades["hotel"] == ["Hotel Um", "Hotel Um"]
    pax.descartar()
    assert pagina_teste.evaluate("window.gravacoes") == 0
