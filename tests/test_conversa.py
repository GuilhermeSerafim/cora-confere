import json
from dataclasses import replace

import pytest

from paxpro_demo.conversa import Conversa
from paxpro_demo.config import ConfigInvalida, carregar_config
from paxpro_demo.interpretacao import Interpretador
from paxpro_demo.janela import texto_do_turno
from paxpro_demo.modelos import Recibo
from paxpro_demo.paxpro import Cartao, EstadoItem, Financeiro, Financeiros, PaxProErro
from paxpro_demo.registro import Registro, digest_revisao
from test_criacao import Agencia
from test_interpretacao import campo, resposta_api


EMAIL = """Confirmação de hospedagem R-123 no Hotel Jardim
Operadora Exemplo · emissão 08/12/2026 · 10 a 13/01/2027
Hóspede Ana Teste · Double · Standard · Café · R$ 840,00"""
SEGREDOS = ("login-sentinela", "senha-sentinela", "chave-sentinela")


def servir(chamada):
    payload = json.loads(chamada["input"][-1]["content"])
    if "confirmacao" in payload:
        item = dict(hotel=campo("Hotel Jardim"), fornecedor=campo("Operadora Exemplo"),
                    emissao=campo("2026-12-08", "08/12/2026"), entrada=campo("2027-01-10", "10 a 13/01/2027"),
                    saida=campo("2027-01-13", "10 a 13/01/2027"), categoria=campo("Standard"),
                    localizador=campo("R-123"), acomodacao=campo("Double"), regime=campo("Café"),
                    viajantes=[dict(nome=campo("Ana"), sobrenome=campo("Teste"))], tarifa_brl=campo("R$ 840,00"))
        return {"itens": [item], "comprador": None}
    if "Paulo" in payload["resposta"]:
        return resposta_api("correcao", alteracoes=[dict(campo="comprador", fonte="Paulo Teste",
                                   valor=dict(nome=campo("Paulo"), sobrenome=campo("Teste")))])
    return resposta_api("aprovacao")  # Mesmo um classificador permissivo precisa de revisão e resposta explícita.


class AgenciaConversa(Agencia):
    sessao = True
    desabilitado = reabrir = False
    numero_cancelado = None

    def conferir_conta(self):
        if not self.sessao:
            raise PaxProErro(SEGREDOS[1])

    def restaurar(self):
        super().restaurar()
        self.sessao = True

    def cartao(self, numero):
        f = self.vendas[numero]
        return Cartao(numero, f.titulo, f.estado)

    def abrir_item_cancelamento(self, cartao):
        return self.estado_item(cartao.numero)

    def estado_item(self, numero):
        f = self.vendas[numero]
        h = f.dados.itens[0]
        r = Recibo(conta=self.conta, numero=numero, titulo=f.titulo, localizador=h.localizador,
                   hotel=h.hotel, hospede="Ana Teste", entrada=h.entrada, saida=h.saida, posicao_item="1",
                   id_viajante=f.id_viajante, id_contato=f.id_contato, digest=digest_revisao(f.revisao))
        return EstadoItem(r, self.desabilitado, self.reabrir)

    def financeiros(self, numero, *, antes_de_confirmar):
        vazio = Financeiro(True, 0, 0, 0)
        return Financeiros(vazio, vazio)

    def remover_viajante(self, recibo):
        self.desabilitado = True

    def cancelar_item(self, recibo):
        self.reabrir = True

    def salvar_cancelamento(self, recibo):
        self.numero_cancelado = recibo.numero
        self.vendas[recibo.numero] = replace(self.vendas[recibo.numero], estado="CANCELADA")


@pytest.fixture
def ambiente(cliente_ia, tmp_path):
    cliente, chamadas = cliente_ia(servir)
    reg = Registro(tmp_path / "registro.sqlite3")
    pax = AgenciaConversa()
    chat = Conversa(Interpretador(cliente, "modelo-teste"), pax, reg, segredos=SEGREDOS)
    yield chat, pax, reg, chamadas
    reg.fechar()


def test_conversa_cria_corrige_e_cancela_o_mesmo_numero(ambiente):
    chat, pax, _, _ = ambiente
    inicial = chat.iniciar()
    primeiro = chat.enviar(EMAIL, inicial.revisao)
    assert texto_do_turno(primeiro).endswith(primeiro.mensagem + "\n" + primeiro.pergunta)
    assert "Ana Teste como responsável" in primeiro.pergunta
    corrigido = chat.enviar("Quem comprou foi Paulo Teste.", primeiro.revisao)
    assert "Paulo Teste" in corrigido.mensagem and "Posso lançar assim?" == corrigido.pergunta
    chat.enviar("pode", primeiro.revisao)
    assert pax.gravacoes == 0
    chat.enviar(EMAIL + "\npode", corrigido.revisao)
    assert pax.gravacoes == 0
    recibo_criado = chat.enviar("pode", corrigido.revisao).recibo
    assert recibo_criado.hospede == "Ana Teste"
    assert pax.vendas[recibo_criado.numero].dados.comprador.nome == "Paulo"
    assert pax.gravacoes == 1
    pedido = chat.enviar("cancele essa venda", chat.turno.revisao)
    assert "321" in pedido.mensagem and "Posso cancelar" in pedido.pergunta
    chat.enviar("sim", corrigido.revisao)
    assert pax.numero_cancelado is None
    cancelada = chat.enviar("sim", pedido.revisao)
    assert "CANCELADA" in cancelada.mensagem
    numero_cancelado = pax.numero_cancelado
    assert recibo_criado.numero == numero_cancelado
    assert "já consta como CANCELADA" in chat.enviar("cancele essa venda", cancelada.revisao).mensagem


def test_retomada_apos_perda_de_sessao_invalida_aprovacao(ambiente):
    chat, pax, _, _ = ambiente
    atual = chat.enviar(EMAIL, chat.iniciar().revisao)
    pax.sessao = False
    perdido = chat.enviar("pode", atual.revisao)
    assert "retomar" in texto_do_turno(perdido).lower()
    assert not any(s in texto_do_turno(perdido) for s in SEGREDOS)
    pronto = chat.enviar("retomar", perdido.revisao)
    assert pax.restauracoes == 1
    chat.enviar("pode", atual.revisao)
    assert pax.gravacoes == 0
    assert "confirmação" in pronto.mensagem.lower()


def test_abertura_reconcilia_antes_do_proximo_email_e_guarda_recibo(ambiente):
    chat, pax, reg, chamadas = ambiente
    pax.perder_resposta = True
    t = chat.enviar(EMAIL, chat.iniciar().revisao)
    incerto = chat.enviar("pode", t.revisao)
    assert "pendente" in incerto.mensagem.lower()
    novo = Conversa(chat.interpretador, pax, reg)
    inicio = novo.iniciar()
    assert "pendente" in inicio.mensagem.lower()
    antes = len(chamadas)
    novo.enviar(EMAIL, inicio.revisao)
    assert len(chamadas) == antes and pax.gravacoes == 1
    pax.busca_indisponivel = False
    recuperado = novo.enviar("retomar", novo.turno.revisao)
    assert recuperado.recibo.numero == "321" and pax.gravacoes == 1
    assert "Posso cancelar" in novo.enviar("cancele essa venda", recuperado.revisao).pergunta


def test_config_e_credenciais_ficam_fora_da_conversa_modelo_e_registro(monkeypatch, tmp_path, ambiente):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    pasta = tmp_path / "PaxProDemo"
    pasta.mkdir()
    arquivo = pasta / ".env"
    arquivo.write_text("PAXPRO_CONTA=Agência Demo\nPAXPRO_LOGIN=login-sentinela\n"
                       "PAXPRO_SENHA=senha-sentinela\nOPENAI_API_KEY=chave-sentinela\n", encoding="utf-8-sig")
    with pytest.raises(ConfigInvalida, match="OPENAI_MODEL") as falha:
        carregar_config()
    with arquivo.open("a", encoding="utf-8") as f:
        f.write("OPENAI_MODEL=modelo-teste\n")
    cfg = carregar_config()
    assert (cfg.login, cfg.senha, cfg.chave_api) == SEGREDOS
    chat, _, reg, chamadas = ambiente
    chat.iniciar()
    t = chat.enviar(EMAIL, chat.turno.revisao)
    for segredo in SEGREDOS:
        assert not chat.pode_exibir("Trecho " + segredo)
        bloqueado = chat.enviar(segredo, t.revisao)
        assert segredo not in texto_do_turno(bloqueado)
    resultado = chat.enviar("pode", t.revisao)
    assert resultado.recibo is not None
    verificado = str(chamadas) + repr(cfg) + str(falha.value) + texto_do_turno(resultado)
    for s in SEGREDOS:
        assert s not in verificado
        assert s.encode() not in reg.caminho.read_bytes()


def test_candidatas_exibidas_na_pergunta_sem_segredos_do_cadastro(ambiente):
    from test_criacao import confirmacao, ficha
    chat, pax, _, chamadas = ambiente
    doc = confirmacao(ref="R-123", saida=15)
    doc.itens[0].hotel = "Outra hospedagem " + SEGREDOS[0]
    pax.vendas["97"] = ficha("97", doc)
    t = chat.enviar(EMAIL, chat.iniciar().revisao)
    assert "venda 97" in t.mensagem and SEGREDOS[0] not in t.mensagem
    chat.enviar("Explique as opções", t.revisao)
    entrada = json.loads(chamadas[-1]["input"][-1]["content"])
    assert all(s in entrada["pergunta"] for s in ("venda 97", "Hotel Jardim", "Outra hospedagem"))
    assert SEGREDOS[0] not in str(chamadas)


def test_trabalhador_permite_reconectar_apos_falha_do_servico(ambiente):
    from queue import Queue
    from threading import Event, Thread, get_ident
    from paxpro_demo.janela import _trabalhar

    chat, _, _, _ = ambiente
    ids = []
    def fabrica():
        ids.append(get_ident())
        if len(ids) == 1:
            raise PaxProErro(SEGREDOS[1])
        return chat

    def falhou(*args):
        ids.append(get_ident())
        raise RuntimeError(SEGREDOS[0])

    chat.enviar = falhou
    entradas, saidas, fim = Queue(), Queue(), Event()
    operario = Thread(target=_trabalhar, args=(fabrica, entradas, saidas, fim))
    operario.start()
    try:
        _, indisponivel = saidas.get(timeout=5)
        assert "retomar" in indisponivel.mensagem and SEGREDOS[1] not in indisponivel.mensagem
        entradas.put(("retomar", indisponivel.revisao))
        _, pronto = saidas.get(timeout=5)
        entradas.put((EMAIL, pronto.revisao))
        assert saidas.get(timeout=5) == (EMAIL, None)
        _, falha = saidas.get(timeout=5)
        assert "retomar" in falha.mensagem.lower() and SEGREDOS[0] not in falha.mensagem
        assert operario.is_alive() and set(ids) == {operario.ident}
    finally:
        fim.set()
        entradas.put(("", None))
        operario.join(5)

def test_transcreve_mensagem_enquanto_o_servico_esta_ocupado(ambiente):
    from queue import Queue
    from threading import Event, Thread
    from paxpro_demo.janela import _trabalhar

    chat, _, _, _ = ambiente
    ocupado, liberar, fim = Event(), Event(), Event()
    def aguardar(*args):
        ocupado.set()
        liberar.wait(5)
        return chat.turno
    chat.enviar = aguardar
    entradas, saidas = Queue(), Queue()
    operario = Thread(target=_trabalhar, args=(lambda: chat, entradas, saidas, fim))
    operario.start()
    try:
        _, inicio = saidas.get(timeout=5)
        entradas.put((EMAIL, inicio.revisao))
        assert ocupado.wait(2)
        assert saidas.get(timeout=1) == (EMAIL, None)
    finally:
        liberar.set()
        fim.set()
        entradas.put(("", None))
        operario.join(5)


def test_falha_ao_conferir_pendencias_reabre_a_sessao_pela_conversa(ambiente):
    from queue import Queue
    from threading import Event, Thread
    from paxpro_demo.janela import _trabalhar

    chat, _, _, _ = ambiente
    class SessaoIncompleta:
        fechada = False
        def iniciar(self):
            raise RuntimeError(SEGREDOS[0])
        def fechar(self):
            self.fechada = True

    incompleta = SessaoIncompleta()
    sessoes = iter((incompleta, chat))
    entradas, saidas, fim = Queue(), Queue(), Event()
    operario = Thread(target=_trabalhar, args=(lambda: next(sessoes), entradas, saidas, fim))
    operario.start()
    try:
        _, inicio = saidas.get(timeout=5)
        assert incompleta.fechada
        assert "retomar" in inicio.mensagem and SEGREDOS[0] not in inicio.mensagem
        entradas.put(("retomar", inicio.revisao))
        _, pronta = saidas.get(timeout=5)
        assert "Cole uma confirmação" in pronta.mensagem
    finally:
        fim.set()
        entradas.put(("", None))
        operario.join(5)
