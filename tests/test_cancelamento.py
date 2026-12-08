from dataclasses import replace

import pytest

from paxpro_demo.cancelamento import Cancelamento
from paxpro_demo.modelos import Resposta, Recibo
from paxpro_demo.paxpro import Cartao, EstadoItem, Financeiro, Financeiros, PaxProErro
from paxpro_demo.registro import Registro
from datetime import date


class Agencia:
    conta = "Agência Demo"

    def __init__(self, registro):
        self.registro = registro
        self.r = Recibo(conta=self.conta, numero="999", titulo="TESTE A", localizador="A",
                        hotel="Hotel Um", hospede="Ana Teste", entrada=date(2027, 1, 10),
                        saida=date(2027, 1, 13), posicao_item="1", id_viajante="45",
                        id_contato="89", digest="a"*64)
        self.c = Cartao("999", "TESTE A", "Vendas abertas")
        self.e = EstadoItem(self.r, False, False)
        vazio = Financeiro(True, 0, 0, 0)
        self.fin = Financeiros(vazio, vazio)
        self.acoes = []
        self.falha = None
        self.aberturas = 0

    def cartao(self, numero):
        return self.c

    def abrir_item_cancelamento(self, cartao):
        self.aberturas += 1
        return self.e

    def financeiros(self, numero, *, antes_de_confirmar):
        if self.falha == "aviso":
            antes_de_confirmar()
            assert self.registro.pendentes()[0].navegacoes == 1
        return self.fin

    def estado_item(self, numero):
        return self.e

    def registrar(self, fase):
        assert self.registro.pendentes()[0].fase == fase
        self.acoes.append(fase)

    def remover_viajante(self, recibo):
        self.registrar("remover_viajante")
        self.e = replace(self.e, desabilitado=True)
        if self.falha == "queda":
            raise PaxProErro("Sessão perdida.")

    def cancelar_item(self, recibo):
        self.registrar("cancelar_item")
        self.e = replace(self.e, reabrir=True)

    def salvar_cancelamento(self, recibo):
        self.registrar("salvar_final")
        if self.falha != "ativa":
            self.c = replace(self.c, status="CANCELADA")
        if self.falha in ("ativa", "salva"):
            raise PaxProErro("Resposta perdida.")


@pytest.fixture
def ambiente(tmp_path):
    reg = Registro(tmp_path / "r.db")
    p = Agencia(reg)
    yield Cancelamento(p, reg), p, reg
    reg.fechar()


def aprovar(fluxo, turno):
    return fluxo.responder(Resposta(tipo="aprovacao"), turno.revisao)


def test_venda_ainda_nao_embarcada_exige_revisao_para_cancelar(ambiente):
    fluxo, pax, _ = ambiente
    pax.c = replace(pax.c, status="Ainda não embarcado")
    turno = fluxo.iniciar(pax.r)
    assert "Posso cancelar" in turno.pergunta and pax.acoes == []
    assert "CANCELADA" in aprovar(fluxo, turno).mensagem


@pytest.mark.parametrize("divergencia", ["conta", "numero", "titulo", "hotel", "hospede", "entrada",
                                         "posicao_item", "id_contato", "digest", "status"])
def test_cancelamento_pausa_antes_da_remocao(ambiente, divergencia):
    fluxo, pax, _ = ambiente
    turno = fluxo.iniciar(pax.r)
    if divergencia == "conta":
        pax.conta = "Outra"
    elif divergencia in ("numero", "titulo", "status"):
        pax.c = replace(pax.c, **{divergencia: "Outro"})
    else:
        valor = date(2027, 2, 1) if divergencia == "entrada" else "diferente"
        pax.e = replace(pax.e, recibo=pax.r.model_copy(update={divergencia: valor}))
    assert "CANCELADA" not in aprovar(fluxo, turno).mensagem
    assert pax.acoes == []


@pytest.mark.parametrize("lado", ["cliente", "fornecedor"])
@pytest.mark.parametrize("mudanca", [dict(linhas=1), dict(carregado=False), dict(titulos=1),
                                    dict(pago=1), dict(titulos=None), dict(pago=None)])
def test_bloqueia_financeiro(ambiente, lado, mudanca):
    fluxo, pax, reg = ambiente
    pax.fin = replace(pax.fin, **{lado: replace(getattr(pax.fin, lado), **mudanca)})
    fim = aprovar(fluxo, fluxo.iniciar(pax.r))
    assert lado in fim.mensagem.casefold()
    assert pax.acoes == []
    if 1 in mudanca.values():
        assert "encerrado" in fim.mensagem and "título" in fim.mensagem
        assert not Registro(reg.caminho).pendentes()
    else:
        p, = reg.pendentes()
        assert getattr(p, "financeiro_" + lado) == "inconclusivo"


@pytest.mark.parametrize("acao", ["aviso", "queda"])
def test_parcela_apos_possivel_escrita_preserva_pendencia(ambiente, acao):
    fluxo, pax, reg = ambiente
    pax.falha = acao
    if acao == "queda":
        aprovar(fluxo, fluxo.iniciar(pax.r))
    pax.fin = replace(pax.fin, cliente=Financeiro(True, 1, 0, 0))
    if acao == "aviso":
        aprovar(fluxo, fluxo.iniciar(pax.r))
    reg.fechar()
    novo = Registro(reg.caminho)
    pax.falha = None
    try:
        resultado = Cancelamento(pax, novo).retomar(novo.pendentes()[0])
        assert "pendente" in resultado.mensagem and "cliente" in resultado.mensagem
        p, = novo.pendentes()
        assert p.navegacoes == 1 if acao == "aviso" else p.fase == "remover_viajante"
        assert pax.acoes == ([] if acao == "aviso" else ["remover_viajante"])
    finally:
        novo.fechar()


def test_reinicio_apos_observar_parcela_nao_repete_aprovacao(ambiente, monkeypatch):
    fluxo, pax, reg = ambiente
    pax.fin = replace(pax.fin, cliente=Financeiro(True, 1, 0, 0))
    observar = reg.observar_cancelamento
    def observar_e_quebrar(*args, **kwargs):
        observar(*args, **kwargs)
        raise RuntimeError("interrompido depois de observar")
    monkeypatch.setattr(reg, "observar_cancelamento", observar_e_quebrar)
    with pytest.raises(RuntimeError):
        aprovar(fluxo, fluxo.iniciar(pax.r))
    reg.fechar()
    novo = Registro(reg.caminho)
    pax.fin = replace(pax.fin, cliente=Financeiro(True, 0, 0, 0))
    try:
        fim = Cancelamento(pax, novo).retomar(novo.pendentes()[0])
        assert "encerrado" in fim.mensagem and not novo.pendentes()
        assert pax.acoes == []
    finally:
        novo.fechar()


def test_recusa_revisao_e_referencia_inequivoca(ambiente):
    fluxo, pax, reg = ambiente
    assert fluxo.iniciar(None).pergunta == ""
    t = fluxo.iniciar(pax.r)
    assert all(x in t.mensagem for x in ["999","Ana Teste","Hotel Um","10/01/2027"])
    assert "Posso cancelar" in t.pergunta
    fluxo.responder(Resposta(tipo="aprovacao"), "obsoleta")
    fluxo.responder(Resposta(tipo="recusa"), t.revisao)
    aprovar(fluxo, t)
    assert pax.acoes == [] and reg.pendentes() == []


@pytest.mark.parametrize("falha", [None, "aviso", "salva"])
def test_elegivel_confere_mesmo_cartao(ambiente, falha):
    fluxo, pax, reg = ambiente
    pax.falha = falha
    turno = aprovar(fluxo, fluxo.iniciar(pax.r))
    assert "999" in turno.mensagem and "CANCELADA" in turno.mensagem
    assert pax.c.status == "CANCELADA"
    assert pax.acoes == ["remover_viajante","cancelar_item","salvar_final"]
    assert not reg.pendentes()
    aberturas = pax.aberturas
    assert "CANCELADA" in fluxo.iniciar(pax.r).mensagem
    assert pax.aberturas == aberturas


def test_queda_apos_remocao_reinicia_sem_repetir(ambiente):
    fluxo, pax, reg = ambiente
    pax.falha = "queda"
    assert "pendente" in aprovar(fluxo, fluxo.iniciar(pax.r)).mensagem.lower()
    p, = reg.pendentes()
    assert p.fase == "remover_viajante"
    pax.falha = None
    assert "CANCELADA" in Cancelamento(pax, reg).retomar(p).mensagem
    assert pax.acoes == ["remover_viajante","cancelar_item","salvar_final"]


def test_final_incerto_somente_le_cartao_com_titulo_correto(ambiente):
    fluxo, pax, reg = ambiente
    pax.falha = "ativa"
    assert "pendente" in aprovar(fluxo, fluxo.iniciar(pax.r)).mensagem.lower()
    p, = reg.pendentes()
    assert p.fase == "salvar_final"
    assert (p.financeiro_cliente, p.financeiro_fornecedor, p.retorno_final) == ("vazio", "vazio", "incerto")
    aberturas = pax.aberturas
    for titulo, status in [("TESTE B","CANCELADA"),("TESTE A","Vendas abertas")]:
        pax.c = replace(pax.c, titulo=titulo, status=status)
        assert "pendente" in Cancelamento(pax, reg).retomar(p).mensagem.lower()
    pax.c = replace(pax.c, status="CANCELADA")
    assert "CANCELADA" in Cancelamento(pax, reg).retomar(p).mensagem
    assert pax.aberturas == aberturas and pax.acoes.count("salvar_final") == 1


def test_cartao_ja_cancelado_reconcilia_intencao_pendente_ao_repetir_pedido(ambiente):
    fluxo, pax, reg = ambiente
    pax.falha = "ativa"
    aprovar(fluxo, fluxo.iniciar(pax.r))
    pax.c = replace(pax.c, status="CANCELADA")
    assert "CANCELADA" in Cancelamento(pax, reg).iniciar(pax.r).mensagem
    assert reg.pendentes() == []


def test_retomada_nao_continua_se_mudou_o_viajante(ambiente):
    fluxo, pax, reg = ambiente
    pax.falha = "queda"
    aprovar(fluxo, fluxo.iniciar(pax.r))
    p, = reg.pendentes()
    pax.e = replace(pax.e, recibo=pax.r.model_copy(update={"id_viajante":"outra posição"}))
    assert "pendente" in Cancelamento(pax, reg).retomar(p).mensagem
    assert pax.acoes == ["remover_viajante"]


def test_queda_de_janela_durante_salvamento_reabre_somente_para_conferir(ambiente, monkeypatch):
    from playwright.sync_api import Error
    fluxo, pax, reg = ambiente
    cartao = pax.cartao
    def cartao_sem_janela(numero):
        if pax.acoes and pax.acoes[-1] == "salvar_final":
            raise Error("window closed")
        return cartao(numero)
    monkeypatch.setattr(pax, "cartao", cartao_sem_janela)
    monkeypatch.setattr(pax, "restaurar", lambda: setattr(pax, "cartao", cartao), raising=False)
    fim = aprovar(fluxo, fluxo.iniciar(pax.r))
    assert "CANCELADA" in fim.mensagem and not reg.pendentes()
    assert pax.acoes.count("salvar_final") == 1

def test_r1_viajante_reabilitado_apos_intencao_de_cancelar_impede_financeiro(ambiente, monkeypatch):
    fluxo, pax, reg = ambiente
    def cair(recibo):
        pax.registrar("cancelar_item")
        raise PaxProErro("Sessão perdida.")
    monkeypatch.setattr(pax, "cancelar_item", cair)
    aprovar(fluxo, fluxo.iniciar(pax.r))
    p, = reg.pendentes()
    assert p.fase == "cancelar_item"
    pax.e = replace(pax.e, desabilitado=False)
    pax.falha = "aviso"
    fim = Cancelamento(pax, reg).retomar(p)
    assert "pendente" in fim.mensagem
    assert reg.pendentes()[0].navegacoes == 0
    assert pax.acoes == ["remover_viajante", "cancelar_item"]
