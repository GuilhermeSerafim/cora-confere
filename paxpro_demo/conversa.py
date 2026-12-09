"""Uma conversa por sessão da agência, usada exclusivamente no trabalhador."""
from collections.abc import Callable
import re
from uuid import uuid4

from playwright.sync_api import Error as BrowserError

from .cancelamento import Cancelamento
from .criacao import Criacao
from .interpretacao import ErroInterpretacao, Interpretador
from .modelos import Recibo, Turno
from .paxpro import PaxPro, PaxProErro
from .registro import Registro, chave_operacao


_CANCELAR = re.compile(r"(?:por favor,? )?(?:cancele|cancelar|quero cancelar|pode cancelar)"
                       r" (?:essa|esta|a última|a) venda(?: de teste)?[.!]?", re.I)
_RETOMAR = {"retomar", "reconectar", "tentar novamente"}
_FALHA_SESSAO = (PaxProErro, BrowserError, AssertionError)
_INICIO = "Cole uma confirmação de hospedagem para conferir a reserva no PaxPro."
_RECONEXAO = "Escreva “retomar” para entrar novamente na agência e conferir as pendências."
_PENDENTE = "Escreva “retomar” para conferir o resultado no PaxPro."


def aviso(mensagem: str) -> Turno:
    return Turno(mensagem=mensagem, revisao=uuid4().hex)


def pediu_retomada(texto: str) -> bool:
    return texto.strip().casefold().rstrip(".!") in _RETOMAR


class Conversa:
    def __init__(self, interpretador: Interpretador, paxpro: PaxPro, registro: Registro, *,
                 segredos: tuple[str, ...] = (), fechar_recursos: Callable[[], None] | None = None):
        self.interpretador = interpretador
        self.pax = paxpro
        self.registro = registro
        self._segredos = tuple(s for s in segredos if s)
        self._fechar = fechar_recursos
        self.criacao = Criacao(paxpro, registro)
        self.cancelamento = Cancelamento(paxpro, registro)
        self.operacao: Criacao | Cancelamento | None = None
        self.ultimo_recibo: Recibo | None = None
        self.desconectada = False
        self.turno = aviso(_INICIO)

    def fechar(self):
        if self._fechar:
            self._fechar()

    def pode_exibir(self, texto: str) -> bool:
        return all(s not in texto for s in self._segredos)

    def _publicar(self, turno):
        if turno.pergunta and not (self.pode_exibir(turno.mensagem) and self.pode_exibir(turno.pergunta)):
            return self.interromper("A revisão contém dados de acesso e foi interrompida. "
                                    "Confira os dados de origem antes de refazer a conferência.")
        if turno.recibo:
            self.ultimo_recibo = turno.recibo
            turno = turno.model_copy(update={"mensagem": turno.mensagem + '\nPara cancelar, escreva “cancele essa venda”.'})
        if not turno.pergunta:
            self.operacao = None
        for nome in ("mensagem", "pergunta"):
            valor = getattr(turno, nome)
            if not self.pode_exibir(valor):
                for segredo in sorted(self._segredos, key=len, reverse=True):
                    valor = valor.replace(segredo, "[dado de acesso]")
                turno = turno.model_copy(update={nome: valor})
        self.turno = turno
        return turno

    def _perdeu_sessao(self):
        return self.interromper("A sessão do PaxPro foi interrompida.")

    def interromper(self, motivo):
        self.desconectada = True
        return self._publicar(aviso(motivo + " " + _RECONEXAO))

    def observar_janela(self) -> Turno | None:
        if self.desconectada:
            return None
        try:
            # Em Playwright síncrono, uma chamada ao driver recebe eventos de fechamento.
            self.pax.pagina.wait_for_timeout(1)
            if self.pax.pagina.is_closed() or self.pax.pagina.locator("#login-password").is_visible():
                return self._perdeu_sessao()
        except _FALHA_SESSAO:
            return self._perdeu_sessao()
        return None

    def _pendencias(self):
        return [p for p in self.registro.pendentes() if
                p.chave == chave_operacao(self.pax.conta, p.referencia)]

    def _verificar_acesso(self) -> Turno | None:
        try:
            motivo = self.pax.conferir_acesso_a_vendas()
        except _FALHA_SESSAO:
            return self._perdeu_sessao()
        if motivo:
            return self.interromper(motivo)
        return None

    def iniciar(self):
        if bloqueio := self._verificar_acesso():
            return bloqueio
        self.desconectada = False
        mensagens = []
        recibo = None
        for p in self._pendencias():
            fluxo = self.criacao if p.operacao == "criar" else self.cancelamento
            resultado = fluxo.retomar(p)
            mensagens.append(resultado.mensagem)
            recibo = resultado.recibo or recibo
        mensagens.append(_PENDENTE if self._pendencias() else _INICIO)
        return self._publicar(Turno(mensagem="\n\n".join(mensagens), revisao=uuid4().hex, recibo=recibo))

    def _reconectar(self):
        try:
            self.pax.restaurar()
        except _FALHA_SESSAO:
            return self._perdeu_sessao()
        self.criacao = Criacao(self.pax, self.registro)
        self.cancelamento = Cancelamento(self.pax, self.registro)
        return self.iniciar()

    def enviar(self, texto: str, revisao_exibida: str | None) -> Turno:
        texto = texto.strip()
        if not texto or (revisao_exibida != self.turno.revisao and
                         (revisao_exibida is not None or self.operacao is not None)):
            return self.turno
        if not self.pode_exibir(texto):
            return self._aviso_sobre_turno("Remova os dados de acesso antes de enviar.")
        if self.desconectada:
            return self._reconectar() if pediu_retomada(texto) else self.turno
        if bloqueio := self._verificar_acesso():
            return bloqueio
        if self._pendencias():
            if self.operacao:
                # Outro processo pode ter registrado uma intenção durante a revisão.
                # Descarte o rascunho e confira tudo em uma sessão limpa.
                self.operacao = None
                return self._perdeu_sessao()
            if pediu_retomada(texto):
                return self.iniciar()
            return self._publicar(aviso("Há uma operação pendente de conferência. " + _PENDENTE))
        try:
            if self.operacao:
                pergunta = self.turno.pergunta
                if "a mesma hospedagem?" in pergunta:
                    pergunta = self.turno.mensagem + "\n" + pergunta
                resposta = self.interpretador.interpretar_resposta(texto, pergunta)
                turno = self.operacao.responder(resposta, revisao_exibida)
            elif _CANCELAR.fullmatch(texto):
                self.operacao = self.cancelamento
                turno = self.cancelamento.iniciar(self.ultimo_recibo)
            elif pediu_retomada(texto):
                return self._reconectar()
            else:
                self.ultimo_recibo = None
                self.turno = aviso(_INICIO)
                dados = self.interpretador.extrair(texto)
                self.operacao = self.criacao
                turno = self.criacao.iniciar(dados)
        except ErroInterpretacao as erro:
            return self._aviso_sobre_turno(str(erro))
        if self._pendencias() and not turno.pergunta:
            turno = turno.model_copy(update={"mensagem": turno.mensagem + "\n" + _PENDENTE})
        return self._publicar(turno)

    def _aviso_sobre_turno(self, mensagem):
        # A revisão continua válida. Exiba novamente todo o resumo sob o aviso.
        return self.turno.model_copy(update={"mensagem": mensagem + "\n\n" + self.turno.mensagem})
