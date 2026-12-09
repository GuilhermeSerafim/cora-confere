from copy import deepcopy
from dataclasses import replace
from datetime import date

import pytest

from paxpro_demo.criacao import Criacao
from paxpro_demo.modelos import Alteracao, Confirmacao, Hospedagem, Pessoa, Resposta
from paxpro_demo.paxpro import Ficha, PaxProErro, Revisao
from paxpro_demo.registro import Registro


def confirmacao(ref="A", comprador=True, saida=13):
    return Confirmacao(itens=[Hospedagem(
        fornecedor="Operadora Exemplo", hotel="Hotel Jardim", localizador=ref,
        emissao=date(2026, 12, 8), entrada=date(2027, 1, 10), saida=date(2027, 1, saida),
        acomodacao="Double", categoria="Standard", regime="Café", tarifa_centavos=84000,
        viajantes=[Pessoa(nome="Ana", sobrenome="Teste")],
    )], comprador=Pessoa(nome="Paulo", sobrenome="Teste") if comprador else None)


def revisao(dados):
    pessoa = dados.comprador
    compra = f"{pessoa.nome} {pessoa.sobrenome}" if pessoa else ""
    prevista = None if pessoa else dados.itens[0].viajantes[0]
    pendencias = [] if pessoa else ["comprador"]
    if compra == "Sem Cadastro":
        compra = ""
        pendencias = ["comprador"]
    return Revisao(
        "TESTE " + dados.itens[0].localizador, deepcopy(dados), compra,
        (dados.itens[0].saida - dados.itens[0].entrada).days,
        84000, 84000, 0, 0, 0, 84000, "REAL", pendencias, {},
        "08/12/2026", "Consultora Exemplo", prevista,
    )


def ficha(numero, dados):
    r = revisao(dados)
    return Ficha(numero, r.titulo, "Vendas abertas", r, "1", "456", "789")


class Agencia:
    conta = "Agência Demo"

    def __init__(self):
        self.vendas = {}
        self.buscas = []
        self.rascunho = None
        self.gravacoes = self.restauracoes = 0
        self.perder_resposta = self.busca_indisponivel = False

    def buscar(self, ref):
        assert self.rascunho is None
        self.buscas.append(ref)
        if self.busca_indisponivel:
            raise PaxProErro("busca indisponível")
        return [f for f in self.vendas.values() if f.dados.itens[0].localizador == ref]

    def ler(self, numero):
        return self.vendas[numero]

    def preparar(self, dados):
        assert self.rascunho is None
        self.rascunho = revisao(dados)
        return deepcopy(self.rascunho)

    def conferir_rascunho(self, anterior):
        if self.rascunho is None or replace(self.rascunho, pendencias=[]) != anterior:
            raise PaxProErro("Rascunho alterado")

    def descartar(self):
        self.rascunho = None

    def restaurar(self):
        self.rascunho = None
        self.restauracoes += 1

    def salvar(self):
        self.gravacoes += 1
        dados = deepcopy(self.rascunho.dados)
        if dados.comprador is None:
            dados.comprador = dados.itens[0].viajantes[0]
        self.vendas["321"] = ficha("321", dados)
        self.rascunho = None
        if self.perder_resposta:
            self.busca_indisponivel = True
            raise PaxProErro("janela fechada")
        return "321"


@pytest.fixture
def ambiente(tmp_path):
    pax, registro = Agencia(), Registro(tmp_path / "registro.db")
    yield Criacao(pax, registro), pax, registro
    registro.fechar()


def corrigir(campo, valor):
    return Resposta(tipo="correcao", alteracoes=[Alteracao(campo=campo, valor=valor, fonte=str(valor))])


def aprovar(fluxo, turno):
    return fluxo.responder(Resposta(tipo="aprovacao"), turno.revisao)


def candidata(fluxo, turno, escolha):
    return fluxo.responder(Resposta(tipo="candidata", candidata=escolha), turno.revisao)


@pytest.mark.parametrize("divergencia", [None, "documento", "cadastro", "titulo", "numero", "conta",
                                         "posicao_item", "id_viajante", "id_contato"])
def test_reabrir_app_so_recupera_recibo_da_propria_confirmacao(ambiente, divergencia):
    fluxo, pax, registro = ambiente
    dados = confirmacao()
    original = aprovar(fluxo, fluxo.iniciar(dados)).recibo
    salva = pax.vendas["321"]
    if divergencia == "documento":
        dados.itens[0].tarifa_centavos += 100
    elif divergencia == "cadastro":
        salva.revisao.consultor = "Outro"
    elif divergencia == "titulo":
        pax.vendas["321"] = replace(salva, titulo="TESTE Outro")
    elif divergencia == "numero":
        pax.vendas["321"] = replace(salva, numero="322")
    elif divergencia == "conta":
        pax.conta = "Outra agência"
    elif divergencia in ("posicao_item", "id_viajante", "id_contato"):
        pax.vendas["321"] = replace(salva, **{divergencia: "999"})
    turno = Criacao(pax, registro).iniciar(dados)
    assert pax.gravacoes == 1
    if divergencia:
        assert turno.recibo is None
    else:
        assert turno.recibo == original and "já está cadastrada" in turno.mensagem


def test_reabrir_app_criacao_legada_sem_identidade_mantem_duplicata(ambiente):
    from paxpro_demo.registro import chave_operacao, digest_revisao
    _, pax, registro = ambiente
    dados = confirmacao()
    salva = pax.vendas["321"] = ficha("321", dados)
    chave = chave_operacao(pax.conta, "A")
    assert registro.iniciar(chave, "criar", "antiga", referencia="A", digest=digest_revisao(salva.revisao))
    registro.anotar(chave, "concluida", "321")
    turno = Criacao(pax, registro).iniciar(dados)
    assert "já está cadastrada" in turno.mensagem and "321" in turno.mensagem
    assert turno.recibo is None and pax.gravacoes == 0


@pytest.mark.parametrize("campo", ["id_viajante", "id_contato", "posicao_item"])
def test_criacao_sem_identificador_nao_oferece_recibo_ao_reabrir(ambiente, monkeypatch, campo):
    fluxo, pax, registro = ambiente
    ler = pax.ler
    monkeypatch.setattr(pax, "ler", lambda numero: replace(ler(numero), **{campo: ""}))
    dados = confirmacao()
    criada = aprovar(fluxo, fluxo.iniciar(dados))
    assert "321 criada e conferida" in criada.mensagem and criada.recibo is None
    reaberta = Criacao(pax, registro).iniciar(dados)
    assert "já está cadastrada" in reaberta.mensagem and reaberta.recibo is None
    assert pax.gravacoes == 1


def test_corrigir_localizador_e_aprovar_uma_vez(ambiente):
    fluxo, pax, _ = ambiente
    a = fluxo.iniciar(confirmacao())
    b = fluxo.responder(corrigir("localizador", "B"), a.revisao)
    assert a.revisao != b.revisao
    assert pax.buscas == ["A", "B"] and pax.gravacoes == 0
    aprovar(fluxo, a)
    assert pax.gravacoes == 0
    concluida = aprovar(fluxo, b)
    recibo = concluida.recibo
    assert (recibo.numero, recibo.localizador, recibo.hospede, recibo.hotel) == ("321", "B", "Ana Teste", "Hotel Jardim")
    assert (recibo.conta, recibo.posicao_item, recibo.id_viajante, recibo.id_contato) == ("Agência Demo", "1", "456", "789")
    aprovar(fluxo, b)
    assert pax.gravacoes == 1


def test_correcao_encontra_duplicata(ambiente):
    fluxo, pax, _ = ambiente
    pax.vendas["377"] = ficha("377", confirmacao("B"))
    a = fluxo.iniciar(confirmacao())
    existente = fluxo.responder(corrigir("localizador", "B"), a.revisao)
    assert all(t in existente.mensagem for t in ("Ana Teste", "Hotel Jardim", "10/01/2027", "13/01/2027", "377"))
    assert existente.mensagem.rstrip(".").endswith("377")
    assert existente.recibo is None and pax.rascunho is None and pax.gravacoes == 0


def test_varias_candidatas_rejeita_e_confere_restantes(ambiente):
    fluxo, pax, _ = ambiente
    pax.vendas.update({n: ficha(n, confirmacao(saida=i)) for n, i in [("54", 15), ("99", 12)]})
    varias = fluxo.iniciar(confirmacao())
    assert all(t in varias.mensagem for t in ("15/01/2027", "12/01/2027", "13/01/2027", "54", "99"))
    assert "nenhuma" in varias.pergunta.lower()
    segunda = candidata(fluxo, varias, "outra")
    assert "99" in segunda.mensagem and "54" not in segunda.mensagem
    existente = candidata(fluxo, segunda, "mesma")
    assert existente.mensagem.rstrip(".").endswith("99")
    assert existente.recibo is None and pax.gravacoes == 0


@pytest.mark.parametrize("escolha", ["nenhuma", "outra"])
def test_candidata_diferente_permite_nova_revisao(ambiente, escolha):
    fluxo, pax, _ = ambiente
    pax.vendas["65"] = ficha("65", confirmacao(saida=14))
    incerta = fluxo.iniciar(confirmacao())
    aprovar(fluxo, incerta)
    assert pax.gravacoes == 0
    nova = candidata(fluxo, incerta, escolha)
    assert "Posso lançar assim?" == nova.pergunta
    assert pax.gravacoes == 0 and pax.rascunho is not None


def test_corrigir_comprador_sem_trocar_hospede(ambiente):
    fluxo, pax, _ = ambiente
    inicial = fluxo.iniciar(confirmacao(comprador=False))
    assert "responsável pela compra" in inicial.pergunta and "Ana Teste" in inicial.pergunta
    sem_cadastro = fluxo.responder(corrigir("comprador", Pessoa(nome="Sem", sobrenome="Cadastro")), inicial.revisao)
    assert "comprador" in (sem_cadastro.mensagem + sem_cadastro.pergunta).lower()
    aprovar(fluxo, sem_cadastro)
    assert pax.gravacoes == 0
    pronto = fluxo.responder(corrigir("comprador", Pessoa(nome="Paulo", sobrenome="Teste")), sem_cadastro.revisao)
    assert all(v in pronto.mensagem for v in ("Ana Teste", "Paulo Teste", "Operadora Exemplo", "840,00", "TESTE A"))
    assert aprovar(fluxo, pronto).recibo.numero == "321"
    assert pax.vendas["321"].dados.comprador.nome == "Paulo"
    assert pax.vendas["321"].dados.itens[0].viajantes[0].nome == "Ana"


def test_recusa_descarta(ambiente):
    fluxo, pax, _ = ambiente
    turno = fluxo.iniciar(confirmacao())
    fluxo.responder(Resposta(tipo="recusa"), turno.revisao)
    aprovar(fluxo, turno)
    assert pax.rascunho is None and pax.gravacoes == 0


def test_perda_apos_clique_retomada_so_consulta(ambiente):
    fluxo, pax, registro = ambiente
    pax.perder_resposta = True
    pendente = aprovar(fluxo, fluxo.iniciar(confirmacao()))
    assert "pendente de conferência" in pendente.mensagem.lower() and pendente.recibo is None
    p, = registro.pendentes()
    assert pax.gravacoes == 1 and pax.restauracoes >= 1
    pax.busca_indisponivel = False
    novo = Criacao(pax, registro)
    reconciliada = novo.retomar(p)
    assert reconciliada.recibo.numero == "321" and pax.gravacoes == 1
    assert registro.pendentes() == []


def test_rascunho_alterado_ou_fechado_invalida_aprovacao(ambiente):
    fluxo, pax, registro = ambiente
    turno = fluxo.iniciar(confirmacao())
    pax.rascunho = replace(pax.rascunho, adicional_centavos=100)
    interrompida = aprovar(fluxo, turno)
    assert "novamente" in (interrompida.mensagem + interrompida.pergunta)
    assert registro.pendentes() == [] and pax.gravacoes == 0
    aprovar(fluxo, turno)
    assert pax.gravacoes == 0


def test_falta_saida_e_limite_de_hospedes(ambiente):
    fluxo, pax, _ = ambiente
    dados = confirmacao()
    dados.itens[0].saida = None
    incompleta = fluxo.iniciar(dados)
    assert "saída" in (incompleta.pergunta + incompleta.mensagem).lower() and pax.rascunho is None
    dados.itens[0].viajantes.append(Pessoa(nome="Ana"))
    limite = fluxo.iniciar(dados)
    assert "um viajante" in limite.mensagem.lower() and pax.rascunho is None



@pytest.mark.parametrize("divergencia", [
    "comprador", "titulo", "numero", "hotel", "sobrenome", "emissao", "diarias", "tarifa",
    "tarifa_total_centavos", "bruto_centavos", "liquido_centavos", "taxas_centavos",
    "desconto_centavos", "adicional_centavos", "moeda", "estado", "mais_de_uma", "data_ilegivel",
])
def test_recibo_exige_ficha_inequivoca_e_todos_os_valores(ambiente, divergencia):
    fluxo, pax, registro = ambiente
    pax.perder_resposta = True
    aprovar(fluxo, fluxo.iniciar(confirmacao()))
    p, = registro.pendentes()
    pax.busca_indisponivel = False
    f = pax.vendas["321"]
    r = f.revisao
    if divergencia == "numero":
        # Número conhecido: até a resposta de uma consulta por número é conferida.
        assert registro.reivindicar(p)
        registro.anotar(p.chave, "incerta", "321")
        p, = registro.pendentes()
        pax.vendas["321"] = replace(f, numero="654")
    elif divergencia == "mais_de_uma":
        pax.vendas["654"] = ficha("654", confirmacao())
    elif divergencia == "comprador":
        r.comprador_exibido = "Ana Teste"
    elif divergencia == "titulo":
        f.titulo = "PRODUÇÃO"
    elif divergencia == "hotel":
        r.dados.itens[0].hotel = "Hotel Outro"
    elif divergencia == "sobrenome":
        r.dados.itens[0].viajantes[0].sobrenome = "Outro"
    elif divergencia == "emissao":
        r.dados.itens[0].emissao = date(2026, 12, 7)
    elif divergencia == "tarifa":
        r.dados.itens[0].tarifa_centavos = 2000
    elif divergencia == "moeda":
        r.moeda = "DÓLAR"
    elif divergencia == "data_ilegivel":
        r.data_venda = "carregando"
    elif divergencia == "estado":
        f.estado = "CANCELADA"
    else:
        setattr(r, divergencia, 500)
    turno = fluxo.retomar(p)
    assert turno.recibo is None and "pendente de conferência" in turno.mensagem
    assert registro.pendentes() and pax.gravacoes == 1


def test_adiamento_nao_grava_e_localizador_pendente_reconcilia(ambiente):
    fluxo, pax, registro = ambiente
    pax.vendas["43"] = ficha("43", confirmacao(saida=15))
    turno = fluxo.iniciar(confirmacao())
    adiado = fluxo.responder(Resposta(tipo="adiamento"), turno.revisao)
    assert "pendente" in adiado.mensagem and pax.gravacoes == 0 and pax.rascunho is None
    nova = candidata(fluxo, fluxo.iniciar(confirmacao()), "outra")
    pax.perder_resposta = True
    assert aprovar(fluxo, nova).recibo is None
    pax.busca_indisponivel = False
    atual = fluxo.iniciar(confirmacao())
    assert atual.recibo.numero == "321" and "anterior" in atual.mensagem.lower()
    assert not registro.pendentes() and pax.gravacoes == 1


def test_conta_mudou_entre_resumo_e_aprovacao(ambiente):
    fluxo, pax, registro = ambiente
    a = fluxo.iniciar(confirmacao())
    pax.conta = "Outra agência"
    assert aprovar(fluxo, a).recibo is None
    assert pax.gravacoes == 0 and not registro.pendentes()


def test_comprador_omitido_uma_aprovacao_grava_o_resumo_exibido(ambiente):
    fluxo, pax, _ = ambiente
    a = fluxo.iniciar(confirmacao(comprador=False))
    assert a.pergunta == "Posso registrar esta venda com Ana Teste como responsável pela compra?"
    b = aprovar(fluxo, a)
    assert b.recibo.numero == "321" and pax.gravacoes == 1
    assert pax.buscas == ["A"]
    assert pax.vendas["321"].dados.comprador == Pessoa(nome="Ana", sobrenome="Teste")
    assert pax.vendas["321"].dados.itens[0].viajantes == [Pessoa(nome="Ana", sobrenome="Teste")]
    aprovar(fluxo, a)
    assert pax.gravacoes == 1


def test_perda_do_rascunho_volta_ao_campo_de_nova_confirmacao(ambiente):
    fluxo, pax, _ = ambiente
    a = fluxo.iniciar(confirmacao())
    pax.rascunho = None
    turno = aprovar(fluxo, a)
    assert not turno.pergunta and "novamente" in turno.mensagem
    assert pax.gravacoes == 0


def test_falha_comprovada_antes_do_clique_libera_nova_revisao(ambiente, monkeypatch):
    from paxpro_demo.paxpro import GravacaoNaoEnviada

    fluxo, pax, registro = ambiente
    a = fluxo.iniciar(confirmacao())
    def janela_fechada():
        assert len(registro.pendentes()) == 1
        raise GravacaoNaoEnviada("rascunho fechado antes do clique")
    with monkeypatch.context() as troca:
        troca.setattr(pax, "salvar", janela_fechada)
        interrompida = aprovar(fluxo, a)
    assert "novamente" in interrompida.mensagem and not interrompida.recibo
    assert not registro.pendentes() and pax.gravacoes == 0
    b = fluxo.iniciar(confirmacao())
    assert b.revisao != a.revisao
    aprovar(fluxo, a)
    assert pax.gravacoes == 0 and aprovar(fluxo, b).recibo.numero == "321"


def test_reconciliacao_da_primeira_estadia_nao_entrega_seu_recibo_a_segunda(ambiente):
    fluxo, pax, registro = ambiente
    pax.perder_resposta = True
    assert not aprovar(fluxo, fluxo.iniciar(confirmacao())).recibo
    segunda = confirmacao(saida=17)
    segunda.itens[0].viajantes = [Pessoa(nome="Bia", sobrenome="Luz")]
    bloqueada = fluxo.iniciar(segunda)
    assert not bloqueada.recibo and "anterior" in bloqueada.mensagem
    pax.perder_resposta = pax.busca_indisponivel = False
    identificar = fluxo.iniciar(segunda)
    assert not identificar.recibo and not registro.pendentes()
    assert "Bia Luz" in identificar.mensagem and "Ana Teste" in identificar.mensagem
    assert "mesma hospedagem" in identificar.pergunta and pax.gravacoes == 1
    pronto = candidata(fluxo, identificar, "outra")
    assert pronto.pergunta == "Posso lançar assim?" and pax.gravacoes == 1


def test_adiar_candidata_mantem_escolha_para_depois(ambiente):
    fluxo, pax, _ = ambiente
    pax.vendas["74"] = ficha("74", confirmacao(saida=15))
    a = fluxo.iniciar(confirmacao())
    adiado = fluxo.responder(Resposta(tipo="adiamento"), a.revisao)
    assert "pendente" in adiado.mensagem and "mesma hospedagem" in adiado.pergunta
    assert adiado.revisao != a.revisao
    assert candidata(fluxo, a, "outra") == adiado and pax.rascunho is None
    assert candidata(fluxo, adiado, "mesma").mensagem.rstrip(".").endswith("74")
    assert pax.gravacoes == 0


@pytest.mark.parametrize(("origem", "valor"), [("candidata", "aguardando"), ("rascunho", "31/02/2027"), ("rascunho", "")])
def test_data_da_venda_ilegivel_interrompe_a_conferencia(ambiente, monkeypatch, origem, valor):
    fluxo, pax, registro = ambiente
    if origem == "candidata":
        pax.vendas["8"] = ficha("8", confirmacao())
        pax.vendas["8"].revisao.data_venda = valor
    else:
        preparar = pax.preparar
        monkeypatch.setattr(pax, "preparar", lambda dados: replace(preparar(dados), data_venda=valor))
    turno = fluxo.iniciar(confirmacao())
    assert not turno.recibo and "novamente" in turno.mensagem
    assert not registro.pendentes() and pax.gravacoes == 0


@pytest.mark.parametrize("comprador", [True, False])
def test_reenvio_do_mesmo_documento_entrega_recibo_recuperado(ambiente, comprador):
    fluxo, pax, registro = ambiente
    dados = confirmacao(comprador=comprador)
    pax.perder_resposta = True
    assert not aprovar(fluxo, fluxo.iniciar(dados)).recibo
    pax.busca_indisponivel = False
    retomada = Criacao(pax, registro).iniciar(dados)
    assert retomada.recibo.numero == "321" and retomada.recibo.hospede == "Ana Teste"
    assert "anterior" in retomada.mensagem.lower() and "recuperad" in retomada.mensagem.lower()
    assert pax.gravacoes == 1 and not registro.pendentes()


@pytest.mark.parametrize("mudanca", ["comprador", "tarifa", "categoria", "ficha_ausente", "documento_incompleto"])
def test_recibo_recuperado_exige_documento_integral_e_ficha_verificada(ambiente, mudanca):
    fluxo, pax, registro = ambiente
    pax.perder_resposta = True
    assert not aprovar(fluxo, fluxo.iniciar(confirmacao())).recibo
    pax.busca_indisponivel = False
    outro = confirmacao()
    if mudanca == "comprador":
        outro.comprador = Pessoa(nome="Bia", sobrenome="Luz")
    elif mudanca == "tarifa":
        outro.itens[0].tarifa_centavos = 10000
    elif mudanca == "categoria":
        outro.itens[0].categoria = "Luxo"
    elif mudanca == "ficha_ausente":
        pax.vendas.clear()
    else:
        outro.itens[0].saida = None
    recebido = Criacao(pax, registro).iniciar(outro)
    assert recebido.recibo is None and pax.gravacoes == 1
    if mudanca == "ficha_ausente":
        assert "pendente de conferência" in recebido.mensagem and registro.pendentes()
    if mudanca == "documento_incompleto":
        assert "saída" in recebido.pergunta and registro.pendentes()
