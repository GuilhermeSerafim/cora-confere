"""Cancelamento de uma venda de teste identificada pelo recibo de criação."""
from hashlib import sha256
from uuid import uuid4

from playwright.sync_api import Error as BrowserError

from .modelos import Recibo, Resposta, Turno
from .paxpro import Cartao, EstadoItem, PaxPro, PaxProErro
from .registro import Pendencia, Registro, chave_operacao


def _hash(texto: str) -> str:
    return sha256(texto.encode("utf-8")).hexdigest()


def _conferir_item(e: EstadoItem, alvo: str, digest: str, fase: str | None) -> Recibo:
    if e.recibo.hash_alvo() != alvo:
        raise PaxProErro("A hospedagem ou o viajante diverge do recibo aprovado.")
    if e.reabrir and (not e.desabilitado or fase != "cancelar_item"):
        raise PaxProErro("O estado do produto diverge da etapa registrada.")
    if e.desabilitado and not fase:
        raise PaxProErro("O viajante já estava desabilitado antes da remoção aprovada.")
    if fase == "cancelar_item" and not e.desabilitado:
        raise PaxProErro("O viajante voltou a ficar habilitado após a etapa de remoção.")
    if not e.desabilitado and e.recibo.digest != digest:
        raise PaxProErro("Os dados da venda divergem do recibo.")
    return e.recibo.model_copy(update={"digest": digest})


class _FinanceiroBloqueado(PaxProErro):
    def __init__(self, lado):
        super().__init__(f"O financeiro do {lado} indicou título ou valor financeiro registrado.")


class Cancelamento:
    def __init__(self, paxpro: PaxPro, registro: Registro):
        self.pax = paxpro
        self.conta = paxpro.conta
        self.registro = registro
        self.recibo: Recibo | None = None
        self.turno = self._mostrar("")

    def _mostrar(self, mensagem: str, pergunta: str = "") -> Turno:
        self.turno = Turno(mensagem=mensagem, pergunta=pergunta, revisao=uuid4().hex)
        return self.turno

    def _cartao(self, numero: str, titulo_hash: str) -> Cartao:
        if self.pax.conta != self.conta:
            raise PaxProErro("A conta atual diverge do recibo.")
        c = self.pax.cartao(numero)
        if c.numero != numero or not c.titulo.startswith("TESTE ") or _hash(c.titulo) != titulo_hash:
            raise PaxProErro("O número ou o título do cartão diverge do recibo.")
        if c.status not in ("CANCELADA", "Vendas abertas", "Vendas fechadas", "Ainda não embarcado"):
            raise PaxProErro("O estado do cartão está ilegível ou é desconhecido.")
        return c

    def _pendente(self, numero, motivo=""):
        return self._mostrar(f"Venda {numero}: cancelamento pendente de conferência no PaxPro. {motivo}".rstrip())

    def _reler_cartao(self, numero, titulo_hash):
        try:
            return self._cartao(numero, titulo_hash)
        except BrowserError:
            self.pax.restaurar()
            return self._cartao(numero, titulo_hash)

    def _ja_cancelada(self, recibo):
        chave = chave_operacao(self.conta, recibo.numero)
        for p in self.registro.pendentes():
            if (p.chave == chave and p.operacao == "cancelar" and p.digest == recibo.digest
                    and p.titulo_hash == _hash(recibo.titulo) and p.alvo_hash == recibo.hash_alvo()):
                self.registro.reconciliar(p, recibo.numero)
        return self._mostrar(f"Venda {recibo.numero} já consta como CANCELADA no PaxPro.")

    def iniciar(self, recibo: Recibo | None) -> Turno:
        self.recibo = None
        if not recibo:
            return self._mostrar("Preciso do recibo da venda de teste para identificar qual hospedagem cancelar.")
        if recibo.conta != self.conta or not recibo.numero.isascii() or not recibo.numero.isdigit():
            return self._mostrar("O recibo não identifica a venda nesta agência.")
        try:
            c = self._cartao(recibo.numero, _hash(recibo.titulo))
            if c.status == "CANCELADA":
                return self._ja_cancelada(recibo)
        except PaxProErro as erro:
            return self._mostrar(str(erro))
        except (BrowserError, AssertionError):
            return self._mostrar("Não consegui conferir o cartão da venda no PaxPro.")
        self.recibo = recibo
        return self._mostrar(f"Venda {c.numero} · {c.titulo}\n{recibo.hospede} · {recibo.hotel}\n"
                             f"{recibo.entrada:%d/%m/%Y} a {recibo.saida:%d/%m/%Y} · Reserva {recibo.localizador}",
                             "Posso cancelar essa venda de teste no PaxPro?")

    def responder(self, resposta: Resposta, revisao: str) -> Turno:
        r = self.recibo
        if r is None or revisao != self.turno.revisao:
            return self.turno
        if resposta.tipo in ("recusa", "adiamento"):
            self.recibo = None
            return self._mostrar("Pedido de cancelamento encerrado.")
        if resposta.tipo != "aprovacao":
            return self._mostrar(self.turno.mensagem, self.turno.pergunta)
        self.recibo = None
        chave = chave_operacao(self.conta, r.numero)
        titulo, alvo = _hash(r.titulo), r.hash_alvo()
        try:
            c = self._cartao(r.numero, titulo)
            if c.status == "CANCELADA":
                return self._ja_cancelada(r)
            antiga = next((p for p in self.registro.pendentes()
                           if p.chave == chave and p.operacao == "cancelar"), None)
            if antiga:
                if (antiga.titulo_hash, antiga.alvo_hash, antiga.digest) != (titulo, alvo, r.digest):
                    return self._pendente(r.numero, "O recibo diverge do cancelamento anterior.")
                return self.retomar(antiga)
            _conferir_item(self.pax.abrir_item_cancelamento(c), alvo, r.digest, None)
        except PaxProErro as erro:
            return self._mostrar(str(erro))
        except (BrowserError, AssertionError, ValueError):
            return self._mostrar("Não consegui identificar a hospedagem e o viajante no PaxPro.")
        if not self.registro.iniciar(chave, "cancelar", revisao, referencia=r.numero, digest=r.digest,
                                    titulo_hash=titulo, alvo_hash=alvo):
            return self._pendente(r.numero)
        return self._executar(chave, r.numero, titulo, alvo, r.digest, None)

    def retomar(self, pendencia: Pendencia) -> Turno:
        p = pendencia
        self.recibo = None
        if (p.operacao != "cancelar" or p.referencia != p.numero or not p.titulo_hash or not p.alvo_hash
                or p.chave != chave_operacao(self.conta, p.referencia) or p not in self.registro.pendentes()):
            return self._pendente(p.referencia, "A identificação da operação está incompleta.")
        try:
            c = self._reler_cartao(p.referencia, p.titulo_hash)
            if c.status == "CANCELADA":
                if self.registro.reconciliar(p, c.numero):
                    return self._mostrar(f"Venda {c.numero} conferida no histórico: CANCELADA.")
                return self._pendente(c.numero)
            if p.fase == "salvar_final" or not self.registro.reivindicar(p):
                return self._pendente(p.referencia)
        except (PaxProErro, BrowserError, AssertionError):
            return self._pendente(p.referencia)
        return self._executar(p.chave, p.referencia, p.titulo_hash, p.alvo_hash, p.digest, p.fase, p)

    def _executar(self, chave, numero, titulo, alvo, digest, fase, anterior=None):
        concluida = False
        retirada = False
        motivo = ""
        try:
            if anterior:
                for lado in ("cliente", "fornecedor"):
                    if getattr(anterior, "financeiro_" + lado) == "bloqueado":
                        raise _FinanceiroBloqueado(lado)
            cartao = self._verificar_e_cancelar(chave, numero, titulo, alvo, digest, fase)
            concluida = cartao.status == "CANCELADA"
        except _FinanceiroBloqueado as erro:
            motivo = str(erro)
            retirada = self.registro.retirar_cancelamento_bloqueado(chave)
        except PaxProErro as erro:
            motivo = str(erro)
        except (BrowserError, AssertionError, ValueError):
            motivo = "Não consegui conferir a etapa atual da venda."
        finally:
            if not retirada:
                self.registro.anotar(chave, "concluida" if concluida else "incerta", numero, operacao="cancelar")
        if retirada:
            return self._mostrar(f"Venda {numero}: pedido de cancelamento encerrado antes de gravar. {motivo}")
        if concluida:
            return self._mostrar(f"Venda {numero} conferida no histórico: CANCELADA.")
        return self._pendente(numero, motivo)

    def _verificar_e_cancelar(self, chave, numero, titulo, alvo, digest, fase) -> Cartao:
        c = self._cartao(numero, titulo)
        if c.status == "CANCELADA":
            return c
        _conferir_item(self.pax.abrir_item_cancelamento(c), alvo, digest, fase)
        fin = self.pax.financeiros(numero, antes_de_confirmar=lambda: self.registro.marcar_navegacao(chave))
        self.registro.observar_cancelamento(chave, cliente=fin.cliente.situacao, fornecedor=fin.fornecedor.situacao)
        lados = (("cliente", fin.cliente), ("fornecedor", fin.fornecedor))
        for nome, lado in lados:
            if lado.situacao == "bloqueado":
                raise _FinanceiroBloqueado(nome)
        for nome, lado in lados:
            if not lado.vazio:
                raise PaxProErro(f"Leitura inconclusiva do financeiro do {nome}.")
        c = self._cartao(numero, titulo)
        if c.status == "CANCELADA":
            return c
        estado = self.pax.abrir_item_cancelamento(c)
        r = _conferir_item(estado, alvo, digest, fase)
        if not estado.desabilitado:
            self.registro.marcar_fase(chave, "remover_viajante")
            self.pax.remover_viajante(r)
            estado = self.pax.estado_item(numero)
            _conferir_item(estado, alvo, digest, "remover_viajante")
            if not estado.desabilitado:
                raise PaxProErro("Remoção do viajante pendente de conferência.")
        if not estado.reabrir:
            self.registro.marcar_fase(chave, "cancelar_item")
            self.pax.cancelar_item(r)
        estado = self.pax.estado_item(numero)
        _conferir_item(estado, alvo, digest, "cancelar_item")
        if not (estado.desabilitado and estado.reabrir):
            raise PaxProErro("O cancelamento do item não pôde ser conferido.")
        self.registro.marcar_fase(chave, "salvar_final")
        try:
            self.pax.salvar_cancelamento(r)
            retorno = "sucesso"
        except (PaxProErro, BrowserError, AssertionError):
            retorno = "incerto"
        self.registro.observar_cancelamento(chave, retorno=retorno)
        return self._reler_cartao(numero, titulo)
