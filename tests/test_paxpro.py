from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from paxpro_demo.conversa import Conversa
from paxpro_demo.interpretacao import Interpretador
from paxpro_demo.modelos import Confirmacao, Hospedagem, Pessoa
from paxpro_demo.registro import Registro

import pytest
from playwright.sync_api import sync_playwright

from paxpro_demo.paxpro import PaxPro, PaxProErro


def dados_financeiros():
    return {"number": 999, "name": "TESTE PRESENTE", "totalLiquidValue": 840, "installmentPayment": [],
            "commissionInstallmentPayment": [], "franchisePackageProviderInstallmentPayment": [],
            "royaltiesInstallmentPayment": [], "directFranchiseProviderPaymentInstallments": [],
            "itens": [{"booking": "TESTE-PRESENTE", "totalProvider": 840,
                       "providerInstallments": [], "directProviderPaymentInstallments": []}]}


@pytest.fixture
def pagina_teste():
    with sync_playwright() as driver:
        browser = driver.chromium.launch()
        page = browser.new_page()
        conteudo = Path(__file__).with_name("fixtures").joinpath("paxpro.html").read_text(encoding="utf-8-sig")
        page.route("https://fixture.test/**", lambda rota: rota.fulfill(body=conteudo, content_type="text/html"))
        page.route("**/api/sale/999", lambda rota: rota.fulfill(json=dados_financeiros()))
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


def abrir_assinatura(pagina, conteudo):
    pagina.route("**/subscription", lambda rota: rota.fulfill(
        content_type="text/html; charset=utf-8",
        body='<span class="px-agency-name">AGÊNCIA TESTE</span>' + conteudo,
    ))
    pagina.goto("https://fixture.test/subscription")


@pytest.mark.parametrize("ja_iniciada", [False, True], ids=["apos-login", "antes-de-enviar"])
def test_assinatura_expirada_bloqueia_conferencia(pagina_teste, cliente_ia, tmp_path, ja_iniciada):
    pax = PaxPro(pagina_teste, "AGÊNCIA TESTE", origem="https://fixture.test")
    cliente, chamadas = cliente_ia()
    registro = Registro(tmp_path / "registro.sqlite3")
    conversa = Conversa(Interpretador(cliente, "modelo-teste"), pax, registro)
    if ja_iniciada:
        inicio = conversa.iniciar()
    abrir_assinatura(pagina_teste, "<h1>Assinatura</h1><span>Expirada</span>")

    turno = conversa.enviar("Minha confirmação de hotel", inicio.revisao) if ja_iniciada else conversa.iniciar()

    assert "assinatura" in turno.mensagem.lower()
    assert "Vendas" in turno.mensagem and "retomar" in turno.mensagem
    assert not turno.pergunta and not turno.recibo
    assert conversa.enviar("Minha confirmação de hotel", turno.revisao) == turno
    assert not chamadas and not registro.pendentes()


def test_situacao_historica_nao_define_assinatura_atual(pagina_teste):
    pax = PaxPro(pagina_teste, "AGÊNCIA TESTE", origem="https://fixture.test")
    abrir_assinatura(pagina_teste, "<h1>Assinatura atual</h1><section><h2>Histórico</h2><span>Expirada</span></section>")

    bloqueio = pax.conferir_acesso_a_vendas()

    assert "assinatura" in bloqueio.lower() and "Vendas" in bloqueio
    assert "expirada" not in bloqueio.lower()


def test_tela_de_assinatura_com_acesso_a_vendas_permite_busca(pagina_teste):
    pax = PaxPro(pagina_teste, "AGÊNCIA TESTE", origem="https://fixture.test")
    abrir_assinatura(pagina_teste, '<a href="/sale/home/">Vendas</a>')

    assert pax.conferir_acesso_a_vendas() is None
    assert [f.numero for f in pax.buscar("TESTE-PRESENTE")] == ["999"]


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


@pytest.mark.parametrize("aviso", ["direto", "fechamento", "desconhecido"])
def test_salvar_uma_vez_so_confirma_aviso_reconhecido(pagina_teste, aviso):
    p = pagina_teste
    pax = preparar_pagina(p, "normal")
    r = pax.preparar(confirmacao())
    pax.conferir_rascunho(r)
    p.evaluate("""modo => {
      const salvar = document.querySelector('#salvar');
      const caixa = document.createElement('div');
      caixa.hidden = true;
      caixa.innerHTML = '<div></div><button>OK</button>';
      document.body.append(caixa);
      const texto = caixa.firstElementChild;
      const sucesso = 'Venda salva com sucesso.';
      let confirma = 0;
      salvar.onclick = () => {
        sessionStorage.setItem('gravacoes', window.gravacoes + 1);
        caixa.hidden = false;
        texto.textContent = modo === 'direto' ? sucesso : modo === 'fechamento'
          ? 'Salvar esta venda resultará no seu fechamento. Deseja continuar?' : 'Remover este viajante?';
      };
      caixa.querySelector('button').onclick = () => {
        document.body.dataset.confirmacoes = ++confirma;
        if (texto.textContent === sucesso) {
          caixa.hidden = true;
          history.replaceState(null, '', '/sale?n=321');
        } else { texto.textContent = sucesso; }
      };
    }""", aviso)
    pax.timeout = 600
    if aviso == "desconhecido":
        with pytest.raises(PaxProErro):
            pax.salvar()
        assert p.locator("body").get_attribute("data-confirmacoes") is None
    else:
        assert pax.salvar() == "321"
        assert p.locator("body").get_attribute("data-confirmacoes") == ("1" if aviso == "direto" else "2")
    with pytest.raises(PaxProErro):
        pax.salvar()
    assert p.evaluate("window.gravacoes") == 1


@pytest.mark.parametrize("mudar", ["valor", "substituir", "conta"])
def test_bloqueia_alteracao_visivel_entre_revisao_e_clique(pagina_teste, mudar):
    p = pagina_teste
    pax = preparar_pagina(p, "normal")
    revisao = pax.preparar(confirmacao())
    pax.conferir_rascunho(revisao)
    if mudar == "valor":
        p.locator('[name="sellAdditionalTax"]').fill("2,00")
    elif mudar == "substituir":
        p.locator("#sale-name").evaluate("el => el.replaceWith(el.cloneNode(true))")
    else:
        p.locator(".px-agency-name").evaluate("el => el.textContent = 'Outra agência'")
    with pytest.raises(PaxProErro):
        pax.salvar()
    assert p.evaluate("window.gravacoes") == 0



def test_edicao_manual_noutro_campo_invalida_rascunho(pagina_teste):
    p = pagina_teste
    pax = preparar_pagina(p, "normal")
    r = pax.preparar(confirmacao())
    # Um horário opcional ou serviço extra também muda o que o PaxPro vai gravar.
    p.locator("article.new-sale-item").evaluate("""el => {
        const hora = document.createElement('input');
        hora.name = 'startTime';
        el.append(hora);
    }""")
    p.locator('[name=startTime]').fill("18:00")
    with pytest.raises(PaxProErro):
        pax.conferir_rascunho(r)
    assert p.evaluate("window.gravacoes") == 0



def test_numero_da_ficha_retido_quando_confirmacao_final_falha(pagina_teste):
    p = pagina_teste
    pax = preparar_pagina(p, "normal")
    pax.conferir_rascunho(pax.preparar(confirmacao()))
    p.locator("#salvar").evaluate("""b => b.onclick = () => {
        sessionStorage.setItem("gravacoes", window.gravacoes + 1);
        history.replaceState(null, '', '/sale?n=432');
    }""")
    pax.timeout = 500
    assert pax.salvar() == "432"
    assert p.evaluate("window.gravacoes") == 1


def test_erro_durante_ultima_leitura_prova_que_clique_nao_foi_enviado(pagina_teste):
    from paxpro_demo.paxpro import GravacaoNaoEnviada

    pax = preparar_pagina(pagina_teste, "normal")
    pax.conferir_rascunho(pax.preparar(confirmacao()))
    pagina_teste.locator(".sale-item-daily").evaluate("el => el.value = 'indisponível'")
    with pytest.raises(GravacaoNaoEnviada, match="diárias"):
        pax.salvar()
    assert pagina_teste.evaluate("window.gravacoes") == 0

def test_cancelamento_em_chromium_conclui_apenas_com_cartao(pagina_teste, tmp_path):
    from paxpro_demo.cancelamento import Cancelamento
    from paxpro_demo.modelos import Resposta
    from paxpro_demo.registro import Registro

    pax = preparar_pagina(pagina_teste, "aviso-financeiro")
    recibo = pax.abrir_item_cancelamento(pax.cartao("999")).recibo
    registro = Registro(tmp_path / "r.db")
    fluxo = Cancelamento(pax, registro)
    turno = fluxo.iniciar(recibo)
    assert pagina_teste.evaluate("window.gravacoes") == 0
    fim = fluxo.responder(Resposta(tipo="aprovacao"), turno.revisao)
    assert "CANCELADA" in fim.mensagem
    assert pax.cartao("999").status == "CANCELADA"
    assert pagina_teste.evaluate("window.gravacoes") == 2
    assert registro.pendentes() == []
    registro.fechar()


@pytest.mark.parametrize("modo,lado,inconclusivo", [
    ("linha-cliente","cliente",False),("linha-fornecedor","fornecedor",True),
    ("ausente-cliente","cliente",True),("ausente-fornecedor","fornecedor",True),
])
def test_regioes_financeiras_reais_com_total_zero(pagina_teste, modo, lado, inconclusivo):
    pax = preparar_pagina(pagina_teste, modo)
    pax.abrir_item_cancelamento(pax.cartao("999"))
    fin = getattr(pax.financeiros("999"), lado)
    assert not fin.vazio
    if inconclusivo:
        assert fin.linhas is None
    else:
        assert fin.linhas == 1 and fin.titulos == fin.pago == 0
    assert pagina_teste.evaluate("window.gravacoes") == 0

def test_aguarda_aviso_e_reconfere_numero_antes_de_dar_ok(pagina_teste):
    pax = preparar_pagina(pagina_teste, "normal")
    recibo = pax.abrir_item_cancelamento(pax.cartao("999")).recibo
    pagina_teste.evaluate("""() => {
        const b = document.querySelector('.remove-traveller');
        b.onclick=()=>setTimeout(()=>{
            history.replaceState(null,'','/sale?n=998');
            const caixa=document.createElement('div');
            caixa.innerHTML='<p>Deseja realmente remover este item?</p><button>Ok</button>';
            caixa.querySelector('button').onclick=()=>sessionStorage.setItem('okIndevido','1');
            document.body.append(caixa);
        },350);
    }""")
    with pytest.raises(PaxProErro, match="venda"):
        pax.remover_viajante(recibo)
    assert pagina_teste.evaluate("sessionStorage.getItem('okIndevido')") is None

def test_icone_sozinho_nao_comprova_cartao_cancelado(pagina_teste):
    pax = preparar_pagina(pagina_teste, "somente-icone")
    with pytest.raises(PaxProErro, match="status"):
        pax.cartao("999")

def test_r1_cancelada_fora_do_indicador_preserva_status_ativo(pagina_teste):
    pax = preparar_pagina(pagina_teste, "outra-etiqueta")
    assert pax.cartao("999").status == "Vendas abertas"


@pytest.mark.parametrize("modo", ["texto-topo", "texto-container"])
def test_r1_texto_direto_na_regiao_de_titulos_do_fornecedor(pagina_teste, modo):
    pax = preparar_pagina(pagina_teste, modo)
    pax.abrir_item_cancelamento(pax.cartao("999"))
    assert not pax.financeiros("999").fornecedor.vazio


@pytest.mark.parametrize("quando", ["callback", "espera"])
def test_r1_aviso_financeiro_reconfere_alvo_no_clique(pagina_teste, quando):
    pax = preparar_pagina(pagina_teste, "aviso-financeiro")
    pax.abrir_item_cancelamento(pax.cartao("999"))
    def marcar():
        pagina_teste.evaluate("""quando=>{
            const b=document.querySelector('main button');
            const trocar=()=>{history.replaceState(null,'','/sale/provider?n=998');b.disabled=false};
            if(quando==='callback')trocar();
            else { b.disabled=true;setTimeout(trocar,350); }
        }""", quando)
    assert not pax.financeiros("999", antes_de_confirmar=marcar).fornecedor.vazio
    assert pagina_teste.evaluate("window.gravacoes") == 0


@pytest.mark.parametrize("lado", ["cliente", "fornecedor"])
def test_r1_resposta_com_parcela_antes_da_renderizacao(pagina_teste, lado):
    pax = preparar_pagina(pagina_teste, "atrasada-" + lado)
    dados = dados_financeiros()
    dados["totalLiquidValue"] = 0
    dados["itens"][0]["totalProvider"] = 0
    if lado == "fornecedor":
        dados["totalLiquidValue"] = 840  # O painel do cliente já foi renderizado.
    parcelas = dados["installmentPayment"] if lado == "cliente" else dados["itens"][0]["providerInstallments"]
    parcelas.append({"price": 0})
    pagina_teste.route("**/api/sale/999", lambda r: r.fulfill(json=dados))
    pax.abrir_item_cancelamento(pax.cartao("999"))
    assert not getattr(pax.financeiros("999"), lado).vazio


@pytest.mark.parametrize("lado", ["cliente", "fornecedor"])
def test_parcela_na_consulta_e_painel_renderizado_encerra_cancelamento(pagina_teste, tmp_path, lado):
    from paxpro_demo.cancelamento import Cancelamento
    from paxpro_demo.modelos import Resposta
    from paxpro_demo.registro import Registro

    pax = preparar_pagina(pagina_teste, "linha-" + lado)
    dados = dados_financeiros()
    parcelas = dados["installmentPayment"] if lado == "cliente" else dados["itens"][0]["providerInstallments"]
    parcelas.append({"price": 0})
    pagina_teste.route("**/api/sale/999", lambda r: r.fulfill(json=dados))
    reg = Registro(tmp_path / "operacoes.db")
    fluxo = Cancelamento(pax, reg)
    recibo = pax.abrir_item_cancelamento(pax.cartao("999")).recibo
    fim = fluxo.responder(Resposta(tipo="aprovacao"), fluxo.iniciar(recibo).revisao)
    assert lado in fim.mensagem and "encerrado" in fim.mensagem
    assert not reg.pendentes() and pagina_teste.evaluate("window.gravacoes") == 0


@pytest.mark.parametrize("lado", ["cliente", "fornecedor"])
def test_r1_resposta_vazia_sem_aplicacao_no_painel_zerado(pagina_teste, lado):
    pax = preparar_pagina(pagina_teste, "sem-render-" + lado)
    dados = dados_financeiros()
    if lado == "cliente":
        dados["totalLiquidValue"] = 0
    else:
        dados["itens"][0]["totalProvider"] = 0
    pagina_teste.route("**/api/sale/999", lambda r: r.fulfill(json=dados))
    pax.abrir_item_cancelamento(pax.cartao("999"))
    assert not getattr(pax.financeiros("999"), lado).vazio


@pytest.mark.parametrize("alteracao", ["numero", "colecao", "total"])
def test_r1_resposta_financeira_exige_identidade_colecoes_e_total_renderizado(pagina_teste, alteracao):
    pax = preparar_pagina(pagina_teste, "normal")
    dados = dados_financeiros()
    if alteracao == "numero":
        dados["number"] = 998
    elif alteracao == "colecao":
        del dados["installmentPayment"]
    else:
        dados["totalLiquidValue"] = 999
    pagina_teste.route("**/api/sale/999", lambda r: r.fulfill(json=dados))
    pax.abrir_item_cancelamento(pax.cartao("999"))
    assert not pax.financeiros("999").cliente.vazio

def test_r1_venda_zero_renderizada_sem_parcelas_continua_elegivel(pagina_teste):
    pax = preparar_pagina(pagina_teste, "venda-zero")
    dados = dados_financeiros()
    dados["totalLiquidValue"] = dados["itens"][0]["totalProvider"] = 0
    pagina_teste.route("**/api/sale/999", lambda r: r.fulfill(json=dados))
    pax.abrir_item_cancelamento(pax.cartao("999"))
    fin = pax.financeiros("999")
    assert fin.cliente.vazio and fin.fornecedor.vazio

def test_r1_aguarda_total_que_a_pagina_ainda_esta_aplicando(pagina_teste):
    pax = preparar_pagina(pagina_teste, "total-posterior-cliente")
    pax.abrir_item_cancelamento(pax.cartao("999"))
    fin = pax.financeiros("999")
    assert fin.cliente.vazio and fin.fornecedor.vazio
