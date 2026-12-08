"""Criação de uma hospedagem fictícia a partir da revisão corrente da conversa."""
from dataclasses import replace
from datetime import date
from uuid import uuid4

from playwright.sync_api import Error as BrowserError

from .interpretacao import ErroInterpretacao, aplicar_correcao
from .modelos import Confirmacao, Hospedagem, Pessoa, Recibo, Resposta, Turno
from .paxpro import Ficha, GravacaoNaoEnviada, PaxPro, PaxProErro, Revisao
from .registro import Pendencia, Registro, chave_operacao, digest_revisao


_FALHA_DE_TELA = (PaxProErro, BrowserError, AssertionError)
_CAMPOS = {
    "localizador": "localizador da reserva", "fornecedor": "fornecedor",
    "hotel": "hotel", "emissao": "data de emissão", "entrada": "data de entrada",
    "saida": "data de saída", "acomodacao": "acomodação", "categoria": "categoria",
    "regime": "regime", "tarifa_centavos": "tarifa total em reais",
    "viajantes": "nome e sobrenome do hóspede", "comprador": "comprador",
    "diarias": "diárias", "totais": "totais", "titulo": "título",
}


def _digest_da_tela(revisao: Revisao, *, antes_de_gravar: bool = False) -> str:
    if not revisao.data_venda or not revisao.data_venda.strip():
        raise PaxProErro("A data da venda está vazia no PaxPro.")
    try:
        return digest_revisao(revisao, antes_de_gravar=antes_de_gravar)
    except ValueError:
        raise PaxProErro("Data da venda ilegível na ficha do PaxPro.") from None


def _nome(p: Pessoa) -> str:
    return " ".join(x for x in (p.nome, p.sobrenome) if x)


def _data(d: date | None) -> str:
    return d.strftime("%d/%m/%Y") if d else "a informar"


def _reais(centavos: int) -> str:
    reais = f"{centavos // 100:,}".replace(",", ".")
    return f"R$ {reais},{centavos % 100:02}"


def _identidade(h: Hospedagem) -> tuple:
    def normal(texto):
        return " ".join((texto or "").split()).casefold()
    return (normal(h.localizador), normal(h.hotel), h.entrada, h.saida,
            tuple((normal(p.nome), normal(p.sobrenome)) for p in h.viajantes))


def _estadia(h: Hospedagem) -> str:
    hospedes = ", ".join(_nome(p) for p in h.viajantes) or "hóspede a informar"
    return f"{hospedes} · {h.hotel or 'hotel a informar'} · {_data(h.entrada)} a {_data(h.saida)} · reserva {h.localizador}"


def _resumo(r: Revisao, conta: str) -> str:
    h = r.dados.itens[0]
    proposta = _nome(r.comprador_apos_gravar) if r.comprador_apos_gravar else "a informar"
    comprador = r.comprador_exibido or (proposta + " (previsto ao salvar)")
    return "\n".join((
        f"{r.titulo} · Agência {conta}",
        _estadia(h) + f" · {r.diarias} diária(s)",
        f"Fornecedor: {h.fornecedor} · Emissão: {_data(h.emissao)}",
        f"Acomodação: {h.acomodacao} · Categoria: {h.categoria} · Regime: {h.regime}",
        f"Responsável pela compra: {comprador}",
        f"Data da venda: {r.data_venda} · Consultor: {r.consultor}",
        f"Moeda: {r.moeda} · Tarifa do viajante: {_reais(h.tarifa_centavos)} · Tarifa total da estadia: {_reais(r.tarifa_total_centavos)}",
        f"Bruto: {_reais(r.bruto_centavos)} · Líquido: {_reais(r.liquido_centavos)}",
        f"Taxas: {_reais(r.taxas_centavos)} · Desconto: {_reais(r.desconto_centavos)} · Adicional: {_reais(r.adicional_centavos)}",
    ))


class Criacao:
    def __init__(self, paxpro: PaxPro, registro: Registro):
        self.pax = paxpro
        self.registro = registro
        self.conta = paxpro.conta
        self.turno = Turno(mensagem="", revisao=uuid4().hex)
        self._etapa = "fim"
        self._rascunho = False
        self._dados: Confirmacao | None = None
        self._previa: Revisao | None = None
        self._candidatas: list[Ficha] = []
        self._anteriores: set[str] = set()
        self._apos: int | None = None

    def _mostrar(self, etapa: str, mensagem: str, pergunta="", recibo=None) -> Turno:
        self._etapa = etapa
        self.turno = Turno(mensagem=mensagem, pergunta=pergunta, revisao=uuid4().hex, recibo=recibo)
        return self.turno

    def _descartar(self):
        if self._rascunho:
            self.pax.descartar()
            self._rascunho = False
        self._previa = None

    def _restaurar(self):
        self._rascunho = False
        self._previa = None
        try:
            self.pax.restaurar()
        except _FALHA_DE_TELA:
            return False
        return self.pax.conta == self.conta

    def _interrompido(self):
        self._restaurar()
        return self._mostrar("fim", "A conferência no PaxPro foi interrompida.\n"
                             "Cole a confirmação novamente para revisar.")

    def iniciar(self, dados: Confirmacao) -> Turno:
        try:
            self._descartar()
            self._dados = dados.model_copy(deep=True)
            return self._consultar()
        except _FALHA_DE_TELA:
            return self._interrompido()

    def _consultar(self):
        dados = self._dados
        if len(dados.itens) != 1 or dados.outros_produtos or len(dados.itens[0].viajantes) > 1:
            return self._mostrar("fim", "Esta demonstração aceita uma hospedagem e um viajante por confirmação.\n"
                                 "Cole o texto de uma única hospedagem para continuar.")
        h = dados.itens[0]
        faltam = [rotulo for campo, rotulo in _CAMPOS.items() if campo in Hospedagem.model_fields
                  and campo != "viajantes" and getattr(h, campo) in (None, "")]
        if not h.viajantes or not h.viajantes[0].nome.strip() or not (h.viajantes[0].sobrenome or "").strip():
            faltam.append(_CAMPOS["viajantes"])
        if faltam:
            return self._mostrar("dados", "A confirmação está incompleta.", "Pode informar " + ", ".join(faltam) + "?")
        if self.conta != self.pax.conta:
            raise PaxProErro("A conta da revisão mudou.")
        chave = chave_operacao(self.conta, h.localizador)
        pendente = next((p for p in self.registro.pendentes() if p.operacao == "criar" and p.chave == chave), None)
        if pendente:
            # A intenção anterior pode pertencer a outra estadia com o mesmo localizador.
            conferida = self._conferir_pendencia(pendente)
            if conferida is None:
                return self._mostrar("fim", f"A gravação anterior para a reserva {h.localizador} segue pendente de conferência. "
                                     "Esta confirmação aguarda a identificação dessa venda.")
            # Compare todos os campos da confirmação, mantendo os totais e o cabeçalho verificados.
            if self._documento_confere(conferida, pendente):
                return self._concluida(conferida, pendente, recuperada=True)
            # Para outro documento, prossiga com a busca e a revisão independentes.
        anterior = self.registro.ultima_concluida(chave, "criar")
        self._apos = anterior.id if anterior else None
        self._candidatas = self.pax.buscar(h.localizador)
        self._anteriores = {_digest_da_tela(f.revisao) for f in self._candidatas}
        if anterior and anterior.numero not in {f.numero for f in self._candidatas}:
            return self._pendente()
        if anterior and anterior.alvo_hash and len(self._candidatas) == 1:
            ficha, = self._candidatas
            if (ficha.numero == anterior.numero and ficha.titulo == ficha.revisao.titulo == "TESTE " + h.localizador
                    and ficha.dados.itens[0].localizador == h.localizador
                    and anterior.digest in self._anteriores and self._documento_confere(ficha, anterior)
                    and ficha.estado and ficha.estado.casefold() != "cancelada"):
                recibo = self._recibo(ficha, anterior)
                if recibo and recibo.hash_alvo() == anterior.alvo_hash:
                    return self._existente(ficha, recibo=recibo)
        return self._avaliar_candidatas()

    def _documento_confere(self, ficha: Ficha, registro: Pendencia) -> bool:
        dados = self._dados
        comprador = dados.comprador or dados.itens[0].viajantes[0]
        documento = replace(ficha.revisao, dados=dados, comprador_exibido=_nome(comprador))
        return _digest_da_tela(documento) == registro.digest

    def _avaliar_candidatas(self, *, adiada=False):
        if not self._candidatas:
            return self._preparar()
        primeira = self._candidatas[0]
        if len(self._candidatas) == 1 and _identidade(self._dados.itens[0]) == _identidade(primeira.dados.itens[0]):
            return self._existente(primeira)
        linhas = ["Lançamento pendente para conferir depois."] if adiada else []
        linhas.append("No e-mail: " + _estadia(self._dados.itens[0]))
        for f in self._candidatas:
            linhas.append(f"No PaxPro (venda {f.numero}): " + _estadia(f.dados.itens[0]))
        pergunta = (f"A venda {primeira.numero} é a mesma hospedagem? Responda “É a mesma hospedagem”, "
                    "“É outra hospedagem” ou “Vou conferir depois”.")
        if len(self._candidatas) > 1:
            pergunta += " Você também pode indicar o número de uma delas ou “Nenhuma dessas”."
        return self._mostrar("candidata", "\n".join(linhas), pergunta)

    def _existente(self, f, *, recibo=None):
        return self._mostrar("fim", f"A hospedagem já está cadastrada: {_estadia(f.dados.itens[0])}.\nVenda nº {f.numero}.",
                             recibo=recibo)

    def _escolher(self, escolha):
        escolha = " ".join(escolha.lower().split())
        primeira = self._candidatas[0]
        if escolha in ("mesma", "é a mesma hospedagem"):
            return self._existente(primeira)
        for f in self._candidatas:
            if escolha in (f.numero, "venda " + f.numero):
                return self._existente(f)
        if escolha in ("nenhuma", "nenhuma dessas"):
            self._candidatas.clear()
        elif escolha in ("outra", "é outra hospedagem"):
            self._candidatas.pop(0)
        else:
            return self.turno
        return self._avaliar_candidatas()

    def _preparar(self):
        self._rascunho = True
        r = self.pax.preparar(self._dados)
        self._previa = r
        pendencias = list(r.pendencias)
        perguntar_comprador = self._dados.comprador is None and r.comprador_apos_gravar and not r.comprador_exibido
        if perguntar_comprador and "comprador" in pendencias:
            pendencias.remove("comprador")
        if pendencias or r.ambiguidades:
            campos = ", ".join(_CAMPOS.get(c, c) for c in dict.fromkeys([*pendencias, *r.ambiguidades]))
            detalhes = [f"{_CAMPOS.get(c, c)}: {', '.join(opcoes)}" for c, opcoes in r.ambiguidades.items()]
            if "comprador" in pendencias and self._dados.comprador:
                detalhes.append("Comprador indicado: " + _nome(self._dados.comprador))
            return self._mostrar("dados", "\n".join([f"Pendência no cadastro ou na conferência de {campos}.", *detalhes]),
                                 "Quais dados devo usar para refazer a conferência?")
        if r.titulo != "TESTE " + self._dados.itens[0].localizador:
            raise PaxProErro("Título de teste divergente.")
        if _digest_da_tela(r, antes_de_gravar=True) in self._anteriores:
            self._descartar()
            return self._mostrar("fim", "Uma ficha existente tem os mesmos dados do lançamento revisado. Confira a reserva no PaxPro.")
        resumo = _resumo(r, self.conta)
        if perguntar_comprador:
            nome = _nome(r.comprador_apos_gravar)
            return self._mostrar("comprador", resumo, f"Posso registrar esta venda com {nome} como responsável pela compra?")
        return self._mostrar("aprovar", resumo, "Posso lançar assim?")

    def responder(self, resposta: Resposta, revisao: str) -> Turno:
        if revisao != self.turno.revisao or self._etapa == "fim":
            return self.turno
        try:
            if resposta.tipo == "recusa":
                self._descartar()
                return self._mostrar("fim", "Lançamento descartado.")
            if resposta.tipo == "adiamento":
                if self._etapa == "candidata":
                    return self._avaliar_candidatas(adiada=True)
                self._descartar()
                return self._mostrar("retomar", "Lançamento pendente para conferir depois.",
                                     "Quando estiver pronto, posso retomar a conferência?")
            if self._etapa == "retomar" and resposta.tipo == "aprovacao":
                return self.iniciar(self._dados)
            if resposta.tipo == "correcao":
                try:
                    corrigida = aplicar_correcao(self._dados, resposta)
                except ErroInterpretacao as erro:
                    self._descartar()
                    return self._mostrar("dados", str(erro), "Pode informar a correção completa?")
                return self.iniciar(corrigida)
            if self._etapa == "candidata" and resposta.tipo == "candidata":
                return self._escolher(resposta.candidata)
            if resposta.tipo == "aprovacao" and self._etapa == "comprador":
                # O resumo já identificou o viajante e o comprador previsto na ficha salva.
                # Esta resposta resolve apenas a pendência de papel e autoriza o mesmo rascunho.
                self._previa = replace(self._previa, pendencias=[p for p in self._previa.pendencias if p != "comprador"])
                return self._gravar()
            if resposta.tipo == "aprovacao" and self._etapa == "aprovar":
                return self._gravar()
            return self.turno
        except _FALHA_DE_TELA:
            return self._interrompido()

    def _gravar(self):
        r, token = self._previa, self.turno.revisao
        if self.conta != self.pax.conta:
            raise PaxProErro("A conta da revisão mudou.")
        self.pax.conferir_rascunho(r)
        ref = self._dados.itens[0].localizador
        chave = chave_operacao(self.conta, ref)
        digest = _digest_da_tela(r, antes_de_gravar=True)
        if not self.registro.iniciar(chave, "criar", token, referencia=ref, digest=digest, apos=self._apos):
            self._descartar()
            return self._pendente()
        self._etapa = "fim"
        self._rascunho = False
        numero = None
        try:
            numero = self.pax.salvar()
        except GravacaoNaoEnviada:
            self.registro.retirar_criacao_nao_enviada(chave, token)
            return self._interrompido()
        except _FALHA_DE_TELA:
            self._restaurar()
        # Mesmo um aviso de sucesso não comprova quais dados ficaram gravados.
        self.registro.anotar(chave, "incerta", numero, operacao="criar")
        pendente = next((p for p in self.registro.pendentes() if p.chave == chave and p.revisao == token), None)
        ficha = self._conferir_pendencia(pendente) if pendente else None
        return self._concluida(ficha, pendente, recuperada=False) if ficha else self._pendente()

    def _pendente(self):
        return self._mostrar("fim", "Lançamento pendente de conferência no PaxPro.")

    def retomar(self, pendencia: Pendencia) -> Turno:
        ficha = self._conferir_pendencia(pendencia)
        return self._concluida(ficha, pendencia, recuperada=True) if ficha else self._pendente()

    def _conferir_pendencia(self, pendencia: Pendencia) -> Ficha | None:
        if (pendencia.operacao != "criar" or self.pax.conta != self.conta
                or chave_operacao(self.conta, pendencia.referencia) != pendencia.chave
                or pendencia not in self.registro.pendentes()):
            return None
        try:
            self._descartar()
            fichas = self._localizar(pendencia)
        except _FALHA_DE_TELA:
            if not self._restaurar():
                return None
            try:
                fichas = self._localizar(pendencia)
            except _FALHA_DE_TELA:
                return None
        try:
            conferidas = [f for f in fichas if (
                (not pendencia.numero or f.numero == pendencia.numero)
                and f.estado and f.estado.casefold() != "cancelada"
                and f.titulo == f.revisao.titulo == "TESTE " + pendencia.referencia
                and len(f.dados.itens) == 1 and len(f.dados.itens[0].viajantes) == 1
                and f.dados.itens[0].localizador == pendencia.referencia
                and _digest_da_tela(f.revisao) == pendencia.digest
            )]
        except PaxProErro:
            return None
        if len(conferidas) != 1:
            return None
        f, = conferidas
        recibo = self._recibo(f, pendencia)
        alvo = recibo.hash_alvo() if recibo else None
        return f if self.registro.reconciliar(pendencia, f.numero, alvo_criacao=alvo) else None

    def _recibo(self, f: Ficha, pendencia: Pendencia) -> Recibo | None:
        if not all(valor and valor.strip() for valor in (f.posicao_item, f.id_viajante, f.id_contato)):
            return None
        h = f.dados.itens[0]
        return Recibo(
            conta=self.conta, numero=f.numero, titulo=f.titulo, localizador=h.localizador,
            hospede=_nome(h.viajantes[0]), hotel=h.hotel, entrada=h.entrada, saida=h.saida,
            posicao_item=f.posicao_item, id_viajante=f.id_viajante, id_contato=f.id_contato, digest=pendencia.digest,
        )

    def _concluida(self, f: Ficha, pendencia: Pendencia, *, recuperada: bool) -> Turno:
        h = f.dados.itens[0]
        recibo = self._recibo(f, pendencia)
        resultado = (f"Gravação anterior recuperada e conferida no PaxPro: venda {f.numero}." if recuperada
                     else f"Venda {f.numero} criada e conferida no PaxPro.")
        return self._mostrar("fim", f"{resultado}\n{_estadia(h)}.\n"
                             f"Responsável pela compra: {f.revisao.comprador_exibido}.", recibo=recibo)

    def _localizar(self, p: Pendencia) -> list[Ficha]:
        return [self.pax.ler(p.numero)] if p.numero else self.pax.buscar(p.referencia)
