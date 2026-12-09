"""Operações na interface de Vendas. A sessão pertence ao trabalhador que a abriu."""
from copy import deepcopy
from dataclasses import dataclass, replace
from datetime import date, datetime
from decimal import Decimal
import re
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import Error as BrowserError, Locator, Page, TimeoutError as BrowserTimeout, expect, sync_playwright

from .modelos import Confirmacao, Hospedagem, Pessoa, Recibo
from .registro import digest_revisao


ORIGEM = "https://app.paxpro.com.br"
CADASTROS = {
    "fornecedor": "provider",
    "hotel": "providerService",
    "categoria": "accomodationCategory",
    "regime": "meal",
}
DATAS = {"emissao": "emissionDate", "entrada": "startDate", "saida": "endDate"}
CARTOES = ".cards-container .panel.card"
FIM = "button.see-more-new-sales:disabled"
CARREGANDO = "div.loading-spinner-container"
OBSERVAR_RESUMO = """(() => {
    const seletores = {'/sale/finalize': '.payment-panel .sale-liquid-total',
                       '/sale/provider': '.provider-panel .payment-summary .payment-total-price'};
    const seletor = seletores[location.pathname];
    if (!seletor || window.__renderFinanceiro) return;
    const render = window.__renderFinanceiro = new WeakMap();
    new MutationObserver(mudancas => {
        const campo = document.querySelector(seletor);
        if (campo && mudancas.some(m => campo.contains(m.target) ||
                [...m.addedNodes].some(n => n.contains(campo)))) render.set(campo, performance.now());
    }).observe(document, {subtree:true, childList:true, characterData:true});
})()"""


class PaxProErro(RuntimeError):
    """Operação inconclusiva na interface."""


class GravacaoNaoEnviada(PaxProErro):
    """Falha na releitura anterior à chamada de clique em Salvar venda."""


@dataclass(frozen=True)
class Cartao:
    numero: str
    titulo: str
    status: str


@dataclass(frozen=True)
class EstadoItem:
    recibo: Recibo
    desabilitado: bool
    reabrir: bool


@dataclass(frozen=True)
class Financeiro:
    carregado: bool
    linhas: int | None
    titulos: int | None
    pago: int | None

    @property
    def vazio(self):
        return self.carregado and self.linhas == self.titulos == self.pago == 0

    @property
    def situacao(self):
        if self.vazio:
            return "vazio"
        if not self.carregado or None in (self.linhas, self.titulos, self.pago):
            return "inconclusivo"
        return "bloqueado"


@dataclass(frozen=True)
class Financeiros:
    cliente: Financeiro
    fornecedor: Financeiro


@dataclass
class Revisao:
    titulo: str
    dados: Confirmacao
    comprador_exibido: str
    diarias: int | None
    bruto_centavos: int
    liquido_centavos: int
    taxas_centavos: int
    desconto_centavos: int
    adicional_centavos: int
    tarifa_total_centavos: int
    moeda: str
    pendencias: list[str]
    ambiguidades: dict[str, list[str]]
    data_venda: str
    consultor: str
    comprador_apos_gravar: Pessoa | None = None


@dataclass
class Ficha:
    numero: str
    titulo: str
    estado: str
    revisao: Revisao
    posicao_item: str
    id_viajante: str | None
    id_contato: str | None

    @property
    def dados(self) -> Confirmacao:
        return self.revisao.dados


def _normal(texto: str) -> str:
    return " ".join(texto.split()).casefold()


def _dinheiro(valor: str) -> int:
    if not re.fullmatch(r"(?:\d+|\d{1,3}(?:\.\d{3})+),\d{2}", valor.strip()):
        raise PaxProErro("Valor monetário ilegível no PaxPro.")
    return int(Decimal(valor.strip().replace(".", "").replace(",", ".")) * 100)


def _data(valor: str) -> date | None:
    try:
        return datetime.strptime(valor, "%d/%m/%Y").date() if valor else None
    except ValueError:
        raise PaxProErro("Data ilegível na hospedagem exibida.") from None


def _nome(pessoa: Pessoa) -> str:
    return " ".join(x for x in (pessoa.nome, pessoa.sobrenome) if x)


def _resposta_consulta(resposta, origem, chave, valor, caminho=None):
    u = urlsplit(resposta.url)
    return (
        f"{u.scheme}://{u.netloc}" == origem
        and (caminho is None or u.path in (caminho, '/api' + caminho))
        and resposta.request.method == "GET"
        and resposta.request.resource_type in ("xhr", "fetch")
        and parse_qs(u.query).get(chave) == [valor]
    )


class PaxPro:
    def __init__(self, pagina: Page, conta: str, *, origem: str = ORIGEM, timeout: int = 20000):
        self.pagina = pagina
        self.conta = conta
        self.origem = origem
        self.timeout = timeout
        self._driver = None
        self._browser = None
        self._rascunho = False
        self._campo_titulo = None
        self._aprovada: Revisao | None = None
        self._reabrir = None
        pagina.set_default_timeout(timeout)
        pagina.add_init_script(OBSERVAR_RESUMO)

    @classmethod
    def abrir(cls, conta: str, login: str, senha: str) -> "PaxPro":
        driver = sync_playwright().start()
        try:
            browser = driver.chromium.launch(headless=False)
            pagina = browser.new_page()
            sessao = cls(pagina, conta)
            pagina.goto(ORIGEM + "/sale/home/")
            if urlsplit(pagina.url).netloc != urlsplit(ORIGEM).netloc:
                raise PaxProErro("A página de acesso não pertence ao PaxPro.")
            pagina.locator("#e-mail").fill(login)
            pagina.locator("#login-password").fill(senha)
            pagina.locator("button#login").click()
            sessao.conferir_conta()
            sessao._driver, sessao._browser = driver, browser
            sessao._reabrir = lambda: cls.abrir(conta, login, senha)
            return sessao
        except Exception:
            driver.stop()
            raise PaxProErro("Não foi possível abrir uma sessão na agência configurada.") from None

    def fechar(self) -> None:
        if self._browser:
            try:
                self._browser.close()
            finally:
                self._driver.stop()
                self._browser = None

    def restaurar(self) -> None:
        """Abre nova sessão autenticada na mesma conta após perda da janela ou do login."""
        if self._reabrir is None:
            raise PaxProErro("Não há sessão configurada para reabrir.")
        try:
            self.fechar()
        except BrowserError:
            pass
        nova = self._reabrir()
        self.pagina, self._driver, self._browser = nova.pagina, nova._driver, nova._browser
        self._rascunho = False
        self._campo_titulo = self._aprovada = None

    def conferir_conta(self) -> None:
        atual = urlsplit(self.pagina.url)
        if f"{atual.scheme}://{atual.netloc}" != self.origem or not self.conta.strip():
            raise PaxProErro("Origem ou agência não confirmada.")
        agencia = self.pagina.locator(".px-agency-name:visible")
        agencia.first.wait_for()
        if agencia.count() != 1 or _normal(agencia.inner_text()) != _normal(self.conta):
            raise PaxProErro("Agência exibida diverge da conta configurada.")

    def conferir_acesso_a_vendas(self) -> str | None:
        self.conferir_conta()
        if urlsplit(self.pagina.url).path.rstrip("/") != "/subscription":
            return None
        if self.pagina.locator('a[href="/sale/home/"]:visible').count():
            return None
        return ("O PaxPro abriu a página de assinatura e o acesso a Vendas está indisponível. "
                "Verifique a assinatura com o responsável pela agência.")

    def _painel(self):
        self.conferir_conta()
        if self._rascunho:
            raise PaxProErro("Descarte ou conclua o rascunho antes de mudar de ficha.")
        if urlsplit(self.pagina.url).path.rstrip("/") != "/sale/home":
            self.pagina.locator('a[href="/sale/home/"]').first.click()
        self.pagina.get_by_role("button", name="Buscar Venda", exact=True).wait_for()
        self.conferir_conta()

    def _pesquisar(self, chave: str, valor: str) -> list[tuple[str, str, str]]:
        if not valor.strip() or valor != valor.strip():
            raise PaxProErro("Critério de busca vazio ou inválido.")
        self._painel()
        p = self.pagina
        p.get_by_role("button", name="Buscar Venda", exact=True).click()
        artigo = p.locator("article.modal-screen").filter(has=p.get_by_role("heading", name="Busca", exact=True))
        enviar = artigo.get_by_role("button", name="Buscar Vendas", exact=True)
        enviar.wait_for()
        artigo.get_by_role("button", name="Limpar Busca", exact=True).click()
        artigo.locator("#" + chave).fill(valor)
        for campo in artigo.locator("input:visible").all():
            esperado = valor if campo.get_attribute("id") == chave else ""
            if campo.input_value() != esperado:
                raise PaxProErro("A busca ainda contém filtros concorrentes.")
        # Observe a geração da lista ANTES do clique. O marcador antigo pode continuar visível.
        p.evaluate("""([fim, carregando]) => {
            const visivel = el => el && el.getClientRects().length > 0;
            const anterior = document.querySelector(fim);
            window.__consultaPaxDemo?.observer.disconnect();
            const estado = {mudou:false};
            const observar = () => {
                const atual = document.querySelector(fim);
                if (!visivel(atual) || atual !== anterior || visivel(document.querySelector(carregando)))
                    estado.mudou = true;
            };
            estado.observer = new MutationObserver(observar);
            estado.observer.observe(document.body, {subtree:true, childList:true, attributes:true});
            window.__consultaPaxDemo = estado;
        }""", [FIM, CARREGANDO])
        try:
            parametro = "number" if chave == "saleNumber" else chave
            with p.expect_response(lambda r: _resposta_consulta(r, self.origem, parametro, valor)) as consulta:
                enviar.click()
            resposta = consulta.value
            if not resposta.ok or resposta.finished():
                raise PaxProErro("A consulta do filtro falhou.")
            p.wait_for_function("""([fim, carregando]) => {
                const visivel = el => el && el.getClientRects().length > 0;
                const botao = document.querySelector(fim);
                return window.__consultaPaxDemo.mudou && visivel(botao) &&
                    botao.innerText.trim().toLowerCase() === 'sem mais resultados' &&
                    !visivel(document.querySelector(carregando));
            }""", arg=[FIM, CARREGANDO], timeout=self.timeout)
        except BrowserError:
            raise PaxProErro("Busca inconclusiva ou lista paginada incompleta.") from None
        finally:
            p.evaluate("window.__consultaPaxDemo?.observer.disconnect()")
        self.conferir_conta()
        resultado = []
        for cartao in p.locator(CARTOES + ":visible").all():
            numero = re.fullmatch(r"Venda (\d+)", cartao.locator("span.title-sale").inner_text().strip(), re.I)
            if not numero or (chave == "saleNumber" and numero[1] != valor):
                raise PaxProErro("Número divergente na lista retornada.")
            titulo = cartao.locator(".card-content label.limited-text").inner_text().strip()
            indicador = cartao.locator(".card-content label.card-value:visible")
            cancelada = indicador.inner_text().strip() == "CANCELADA"
            icone = cartao.locator(".status-bar-card img[title]:visible").first.get_attribute("title") or ""
            if cancelada != (_normal(icone) == "cancelada"):
                raise PaxProErro("O texto e o ícone do status do cartão divergem.")
            estado = "CANCELADA" if cancelada else icone
            resultado.append((numero[1], titulo, estado or ""))
        if len({r[0] for r in resultado}) != len(resultado):
            raise PaxProErro("Cartões duplicados na consulta.")
        return resultado

    def buscar(self, localizador: str) -> list[Ficha]:
        resultados = self._pesquisar("booking", localizador)
        if len(resultados) == 1:
            return [self._abrir_cartao(*resultados[0])]
        return [self.ler(numero) for numero, _, _ in resultados]

    def ler(self, numero: str) -> Ficha:
        c = self.cartao(numero)
        return self._abrir_cartao(c.numero, c.titulo, c.status)

    def cartao(self, numero: str) -> Cartao:
        if not re.fullmatch(r"\d+", numero):
            raise PaxProErro("Número de venda inválido.")
        if not self._rascunho and urlsplit(self.pagina.url).path.rstrip("/") != "/sale/home":
            self.conferir_conta()
            # Uma caixa de resposta pode continuar sobre Salvar. Abra a busca por GET,
            # sem reconhecer o aviso ou reenviar uma operação da ficha anterior.
            self.pagina.goto(self.origem + "/sale/home/")
        encontrados = self._pesquisar("saleNumber", numero)
        if len(encontrados) != 1:
            raise PaxProErro("A venda solicitada não foi localizada de forma única.")
        return Cartao(*encontrados[0])

    def _abrir_cartao(self, numero, titulo, estado):
        item = self._editar_cartao(numero)
        revisao, viajante = self._reler(item, [], {})
        if _normal(revisao.titulo) != _normal(titulo):
            raise PaxProErro("Título da ficha diverge do cartão.")
        return Ficha(numero, revisao.titulo, estado, revisao,
                     item.locator("figure.quantity-itens").inner_text().strip(),
                     viajante.get_attribute("data-id"), viajante.get_attribute("data-contactid"))

    def _editar_cartao(self, numero, *, permitir_recolhido=False):
        p = self.pagina
        cartao = p.locator(CARTOES).filter(has=p.get_by_text(f"Venda {numero}", exact=True))
        cartao.locator('figure.step i[title="Editar"]').click()
        p.wait_for_url(lambda url: urlsplit(url).path == "/sale" and parse_qs(urlsplit(url).query).get("n") == [numero])
        self.conferir_conta()
        if permitir_recolhido:
            item = p.locator("article.new-sale-item:not(.empty-item)")
            item.first.wait_for()
            if item.count() != 1:
                raise PaxProErro("É necessária uma única hospedagem.")
        else:
            item = self._item()
        expect(item.locator('[name="booking"]')).not_to_have_value("", timeout=self.timeout)
        return item

    def _item(self):
        artigos = self.pagina.locator("article.new-sale-item:not(.empty-item)")
        artigos.first.wait_for()
        if artigos.count() != 1:
            raise PaxProErro("É necessária uma única hospedagem.")
        artigos.get_by_role("heading", name="Diária da hospedagem", exact=True).wait_for()
        artigos.get_by_role("heading", name="Viajante", exact=True).wait_for()
        if artigos.locator('select[name="saleItemType"]').input_value() != "DAILY_HOSTING":
            raise PaxProErro("O item exibido não é uma diária de hospedagem.")
        return artigos

    def _selecionar(self, grupo: Locator, texto: str, *, tentar_prefixo: bool = True) -> list[str] | None:
        entrada = grupo.locator("input.autocomplete-input")
        caminho = urlsplit(grupo.get_attribute("data-url") or "").path
        # O componente pesquisa no keyup, inclusive quando o preenchimento programático
        # só dispararia input. Aguarde a resposta da consulta com o último caractere.
        termos = dict.fromkeys([texto, texto.split()[0]]) if tentar_prefixo else [texto]
        for termo in termos:
            entrada.click()
            entrada.fill("")
            try:
                with self.pagina.expect_response(
                    lambda r: _resposta_consulta(r, self.origem, "text", termo, caminho)
                ) as evento:
                    entrada.fill(termo)
                    entrada.press("End")
            except BrowserTimeout:
                # Comprador sem resposta não equivale a comprador sem cadastro.
                if not tentar_prefixo:
                    raise
                opcoes = []
                continue
            if not evento.value.ok or evento.value.finished():
                raise PaxProErro("Falha na consulta de cadastro.")
            lista = grupo.locator("ul.autocomplete-list li[data-value]:visible")
            # Aguarda o processamento do evento de conclusão e o próximo desenho da lista.
            self.pagina.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            opcoes = [op.strip() for op in lista.all_inner_texts()]
            exatos = [i for i, op in enumerate(opcoes) if _normal(op) == _normal(texto)]
            if len(exatos) == 1:
                lista.nth(exatos[0]).click()
                expect(entrada).to_have_value(opcoes[exatos[0]])
                return None
            if len(exatos) > 1:
                entrada.fill("")
                entrada.press("Tab")
                return [opcoes[i] for i in exatos]
        entrada.fill("")
        entrada.press("Tab")
        return [op for op in opcoes if _normal(texto) in _normal(op)]

    def _calendario(self, campo, data):
        campo.click()
        calendario = self.pagina.locator("#ui-datepicker-div:visible")
        calendario.locator("select.ui-datepicker-year").select_option(str(data.year))
        calendario.locator("select.ui-datepicker-month").select_option(value=str(data.month - 1))
        dia = calendario.locator(f'td[data-year="{data.year}"][data-month="{data.month-1}"]')
        dia.get_by_role("link", name=str(data.day), exact=True).click()

    def preparar(self, dados: Confirmacao) -> Revisao:
        if dados.outros_produtos or len(dados.itens) != 1 or len(dados.itens[0].viajantes) != 1:
            raise PaxProErro("A demonstração exige uma hospedagem e um viajante.")
        h = dados.itens[0]
        if not h.localizador:
            raise PaxProErro("Informe o localizador antes de abrir uma venda.")
        self._painel()
        p = self.pagina
        p.locator('a[href="/sale"]').first.click()
        p.wait_for_url(self.origem + "/sale")
        self.conferir_conta()
        self._rascunho = True
        pendencias, ambiguidades = [], {}
        titulo = "TESTE " + h.localizador
        p.locator('select[name="saleItemType"]').select_option("DAILY_HOSTING")
        item = self._item()
        for campo, nome in CADASTROS.items():
            valor = getattr(h, campo)
            if valor:
                candidatos = self._selecionar(item.locator(f'.autocomplete-component[data-name="{nome}"]'), valor)
                if candidatos is not None:
                    pendencias.append(campo)
                    if candidatos:
                        ambiguidades[campo] = candidatos
            else:
                pendencias.append(campo)
        item.locator('[name="booking"]').fill(h.localizador)
        for campo, nome in DATAS.items():
            data = getattr(h, campo)
            if data:
                self._calendario(item.locator(f'[name="{nome}"]'), data)
            else:
                pendencias.append(campo)
        acomodacao = item.locator('[name="accomodationType"]')
        opcoes = acomodacao.locator("option").all_text_contents()
        exatas = [op for op in opcoes if h.acomodacao and _normal(op) == _normal(h.acomodacao)]
        if len(exatas) == 1:
            acomodacao.select_option(label=exatas[0])
        else:
            pendencias.append("acomodacao")
        contato = self._contato(item)
        contato.locator('img[title="Contato"]').click()
        hospede = h.viajantes[0]
        item.locator("input.contact-name").fill(hospede.nome)
        item.locator("input.contact-surname").fill(hospede.sobrenome or "")
        item.locator("input.contact-surname").press("Tab")
        if not hospede.sobrenome:
            pendencias.append("sobrenome")
        comprador_proposto = None
        if dados.comprador:
            nome = _nome(dados.comprador)
            candidatos = self._selecionar(p.locator(".select-payer"), nome, tentar_prefixo=False)
            if candidatos is not None:
                if not candidatos and _normal(nome) == _normal(_nome(hospede)):
                    comprador_proposto = hospede
                else:
                    pendencias.append("comprador")
                    if candidatos:
                        ambiguidades["comprador"] = candidatos
        else:
            comprador_proposto = hospede
            pendencias.append("comprador")
        contato.locator('img[title="Recebimento"]').click()
        item.locator('[name="sellCurrency"]').select_option(label="REAL")
        if h.tarifa_centavos is None:
            pendencias.append("tarifa_centavos")
        else:
            tarifa = item.locator('input[name="sellValue"]')
            tarifa.click()
            tarifa.press("ControlOrMeta+A")
            tarifa.press_sequentially(str(h.tarifa_centavos))
            tarifa.press("Tab")
        p.locator("#sale-name").fill(titulo)
        p.locator("#sale-name").press("Tab")
        revisao, _ = self._reler(item, pendencias, ambiguidades)
        visto = revisao.dados.itens[0]
        for campo in ("localizador", *CADASTROS, *DATAS, "acomodacao", "viajantes", "tarifa_centavos"):
            real, previsto = getattr(visto, campo), getattr(h, campo)
            if campo == "viajantes":
                iguais = [_normal(_nome(x)) for x in real] == [_normal(_nome(x)) for x in previsto]
            elif isinstance(real, str) and isinstance(previsto, str):
                iguais = _normal(real) == _normal(previsto)
            else:
                iguais = real == previsto
            if not iguais and campo not in pendencias:
                pendencias.append(campo)
        if h.entrada and h.saida and revisao.diarias != (h.saida - h.entrada).days:
            pendencias.append("diarias")
        if (revisao.moeda != "REAL" or revisao.tarifa_total_centavos != h.tarifa_centavos
                or revisao.bruto_centavos != h.tarifa_centavos or revisao.liquido_centavos != h.tarifa_centavos
                or any((revisao.taxas_centavos, revisao.desconto_centavos, revisao.adicional_centavos))):
            pendencias.append("totais")
        if comprador_proposto and not revisao.comprador_exibido:
            revisao.comprador_apos_gravar = comprador_proposto
        elif dados.comprador and _normal(revisao.comprador_exibido) != _normal(_nome(dados.comprador)):
            if "comprador" not in pendencias:
                pendencias.append("comprador")
        if revisao.titulo != titulo:
            pendencias.append("titulo")
        self._campo_titulo = p.locator("#sale-name").element_handle()
        # A ficha visível pode receber mudanças fora dos campos do resumo (horas, serviços).
        # Vincule a revisão ao elemento original e invalide-a a cada edição do formulário.
        self._campo_titulo.evaluate("""el => {
            el.edicaoDepoisDaRevisao = false;
            const alterado = e => {
                if (e.target.matches('input, select, textarea, [contenteditable]')) {
                    el.edicaoDepoisDaRevisao = true;
                }
            };
            document.addEventListener('input', alterado, true);
            document.addEventListener('change', alterado, true);
        }""")
        self._aprovada = None
        return revisao

    def _contato(self, item):
        linhas = item.locator(".contact-traveler ul.list-edit-itens > li")
        if linhas.count() != 1:
            raise PaxProErro("É necessário identificar um único viajante.")
        return linhas

    def _reler(self, item, pendencias, ambiguidades):
        p = self.pagina
        self.conferir_conta()

        def valor(nome: str) -> str:
            return item.locator(f'[name="{nome}"]').input_value().strip()

        dados = {campo: item.locator(f'[data-name="{nome}"] input.autocomplete-input').input_value() or None
                 for campo, nome in CADASTROS.items()}
        datas = {campo: _data(valor(nome)) for campo, nome in DATAS.items()}
        diarias = item.locator("input.sale-item-daily").input_value().strip()
        try:
            total_diarias = int(diarias) if diarias else None
        except ValueError:
            raise PaxProErro("Quantidade de diárias ilegível no PaxPro.") from None
        if total_diarias is not None and total_diarias < 0:
            raise PaxProErro("Quantidade de diárias negativa no PaxPro.")
        contato = self._contato(item)
        contato.locator('img[title="Contato"]').click()
        pessoa = Pessoa(nome=valor("name"), sobrenome=valor("lastName") or None)
        comprador = p.locator(".select-payer input.autocomplete-input").input_value().strip()
        contato.locator('img[title="Recebimento"]').click()
        h = Hospedagem.model_construct(**dados, **datas, localizador=valor("booking"),
                acomodacao=item.locator('[name=accomodationType] option:checked').inner_text().strip(),
                viajantes=[pessoa], tarifa_centavos=_dinheiro(valor("sellValue")))
        # A tela pode ter copiado a entrada para a saída. Preserve essa divergência na revisão.
        partes = comprador.split(maxsplit=1)
        comprador_lido = Pessoa(nome=partes[0], sobrenome=partes[1] if len(partes)>1 else None) if partes else None
        revisao = Revisao(
            titulo=p.locator("#sale-name").input_value(), dados=Confirmacao.model_construct(itens=[h], comprador=comprador_lido),
            comprador_exibido=comprador, diarias=total_diarias,
            bruto_centavos=_dinheiro(p.locator("#sale-total-gross-value").inner_text()),
            liquido_centavos=_dinheiro(p.locator("#sale-total-value-with-discounts").inner_text()),
            taxas_centavos=_dinheiro(p.locator("#total-cc-taxes").inner_text()),
            desconto_centavos=_dinheiro(valor("clientDiscount")), adicional_centavos=_dinheiro(valor("sellAdditionalTax")),
            tarifa_total_centavos=_dinheiro(valor("totalSellValue")),
            moeda=item.locator('[name="sellCurrency"] option:checked').inner_text().strip(),
            pendencias=pendencias, ambiguidades=ambiguidades, data_venda=p.locator("#sale-date").input_value(),
            consultor=p.locator('[data-name="salesman"] input.autocomplete-input').input_value(),
        )
        return revisao, contato

    def descartar(self) -> None:
        if not self._rascunho:
            return
        self.conferir_conta()
        if self.pagina.url != self.origem + "/sale":
            raise PaxProErro("Não foi possível identificar o rascunho aberto.")
        self.pagina.get_by_role("button", name="Voltar", exact=True).click()
        aviso = self.pagina.get_by_text("Todas as suas alterações não salvas serão perdidas. Tem certeza que deseja sair?", exact=True)
        aviso.wait_for()
        self.pagina.get_by_role("button", name="Ok", exact=True).click()
        self.pagina.wait_for_url(lambda url: urlsplit(url).path.rstrip("/") == "/sale/home")
        self.conferir_conta()
        self._rascunho = False

    def conferir_rascunho(self, anterior: Revisao) -> None:
        """Confere a mesma ficha em branco, a agência e os valores visíveis antes de gravar."""
        self._aprovada = None
        if (not self._rascunho or self.pagina.url != self.origem + "/sale" or self._campo_titulo is None
                or not self._campo_titulo.evaluate("el => el.isConnected && !el.edicaoDepoisDaRevisao && el === document.querySelector('#sale-name')")):
            raise PaxProErro("A janela do rascunho foi fechada ou substituída.")
        self.conferir_conta()
        atual, _ = self._reler(self._item(), [], {})
        if (anterior.pendencias or anterior.ambiguidades or not anterior.titulo.startswith("TESTE ")
                or atual != replace(anterior, comprador_apos_gravar=None)):
            raise PaxProErro("Os dados do rascunho mudaram desde a revisão.")
        self._aprovada = deepcopy(anterior)

    def _numero_na_ficha(self) -> str | None:
        url = urlsplit(self.pagina.url)
        numeros = parse_qs(url.query).get("n", [])
        if (f"{url.scheme}://{url.netloc}" == self.origem and url.path == "/sale"
                and len(numeros) == 1 and re.fullmatch(r"[0-9]+", numeros[0])):
            return numeros[0]
        return None

    def _botao_do_aviso(self, mensagem: Locator):
        # Nos snapshots, o texto e OK ficam no mesmo contêiner. Nunca confirme outra caixa.
        mensagem.wait_for(timeout=self.timeout)
        formulario = mensagem.locator("xpath=ancestor::*[contains(concat(' ',normalize-space(@class),' '),' vex-dialog-form ')][1]")
        caixa = formulario if formulario.count() == 1 else mensagem.locator("xpath=..")
        return caixa.get_by_role("button", name=re.compile(r"^ok$", re.I))

    def _confirmar_aviso(self, mensagem: Locator):
        self._botao_do_aviso(mensagem).click(timeout=self.timeout)

    def _aguardar_salvamento(self) -> str | None:
        fechamento = self.pagina.get_by_text(
            "Salvar esta venda resultará no seu fechamento. Deseja continuar?", exact=True,
        )
        sucesso = self.pagina.get_by_text("Venda salva com sucesso.", exact=True)
        numero = None
        try:
            fechamento.or_(sucesso).filter(visible=True).wait_for(timeout=self.timeout)
            if fechamento.is_visible():
                self._confirmar_aviso(fechamento)
            sucesso.wait_for(timeout=self.timeout)
            numero = self._numero_na_ficha()
            self._confirmar_aviso(sucesso)
            return numero or self._numero_na_ficha()
        except BrowserError:
            numero = numero or self._numero_na_ficha()
            if numero:
                return numero
            raise PaxProErro("Resposta de salvamento inconclusiva.") from None

    def salvar(self) -> str | None:
        """Envia uma vez o rascunho conferido. O resultado exige reabertura independente."""
        if self._aprovada is None:
            raise GravacaoNaoEnviada("O rascunho exige revisão antes de salvar.")
        try:
            self.conferir_rascunho(self._aprovada)
        except PaxProErro as erro:
            raise GravacaoNaoEnviada(str(erro)) from erro
        except (BrowserError, AssertionError):
            raise GravacaoNaoEnviada("A janela do rascunho ficou indisponível antes do clique.") from None
        self._aprovada = self._campo_titulo = None
        self._rascunho = False
        self.pagina.get_by_role("button", name=re.compile("^Salvar venda$", re.I)).click()
        return self._aguardar_salvamento()

    def abrir_item_cancelamento(self, cartao: Cartao) -> EstadoItem:
        if cartao.status == "CANCELADA":
            raise PaxProErro("O cartão já consta como cancelado.")
        self._editar_cartao(cartao.numero, permitir_recolhido=True)
        estado = self.estado_item(cartao.numero)
        if estado.recibo.titulo != cartao.titulo:
            raise PaxProErro("O título da ficha diverge do cartão.")
        return estado

    def estado_item(self, numero: str) -> EstadoItem:
        self.conferir_conta()
        if self._numero_na_ficha() != numero:
            raise PaxProErro("A edição aberta não corresponde ao número da venda.")
        itens = self.pagina.locator("article.new-sale-item:not(.empty-item)")
        if itens.count() != 1 or itens.locator('[name=saleItemType]').input_value() != "DAILY_HOSTING":
            raise PaxProErro("A ficha precisa ter uma única hospedagem.")
        linha = self._contato(itens)
        habilitado = itens.locator('header img[title="Cancelar"]:visible').count()
        reabrir = itens.locator('header img[title="Reabrir"]:visible').count()
        if (habilitado, reabrir) not in ((0, 1), (1, 0)):
            raise PaxProErro("O estado do produto está inconclusivo.")

        contato = linha.locator('img[title="Contato"]')
        if not reabrir and contato.is_visible():
            contato.click()
        aviso = itens.get_by_role("heading", name="Contato desabilitado, reabilitar?", exact=True)
        desabilitado = aviso.is_visible() or (bool(reabrir) and linha.evaluate("e=>e.classList.contains('disabled')"))
        hospede = (linha.get_attribute("data-name") or "").strip()
        if not desabilitado:
            revisao, _ = self._reler(itens, [], {})
            pessoa = revisao.dados.itens[0].viajantes[0]
            nome = _nome(pessoa)
            if hospede and _normal(hospede) != _normal(nome):
                raise PaxProErro("O contato diverge do viajante da posição selecionada.")
            hospede = nome
            digest = digest_revisao(revisao)
            contato.click()
            if itens.locator('button.remove-traveller:visible').count() != 1:
                raise PaxProErro("Não foi possível confirmar o viajante habilitado.")
        else:
            digest = ""
        hosp = Recibo(
            conta=self.conta, numero=numero, titulo=self.pagina.locator("#sale-name").input_value(),
            localizador=itens.locator('[name=booking]').input_value(), hospede=hospede,
            hotel=itens.locator('[data-name=providerService] input.autocomplete-input').input_value(),
            entrada=_data(itens.locator('[name=startDate]').input_value()),
            saida=_data(itens.locator('[name=endDate]').input_value()),
            posicao_item=itens.locator("figure.quantity-itens").text_content().strip(),
            id_viajante=linha.get_attribute("data-id"), id_contato=linha.get_attribute("data-contactid"),
            digest=digest,
        )
        if not all((hosp.hospede, hosp.localizador, hosp.posicao_item, hosp.hotel)):
            raise PaxProErro("A identidade da hospedagem ou do viajante está incompleta.")
        return EstadoItem(hosp, desabilitado, bool(reabrir))

    def _rota_financeira(self, caminho, numero):
        u = urlsplit(self.pagina.url)
        if (f"{u.scheme}://{u.netloc}" != self.origem or u.path != caminho
                or parse_qs(u.query).get("n") != [numero]):
            raise PaxProErro("A página financeira não identifica a venda esperada.")
        self.conferir_conta()

    def _confirmar_navegacao(self, aviso, caminho, numero, antes_de_confirmar):
        if antes_de_confirmar is None:
            raise PaxProErro("O acesso ao financeiro exige autorização para salvar a venda.")
        self._rota_financeira(caminho, numero)
        antes_de_confirmar()
        botao = self._botao_do_aviso(aviso)
        botao.click(trial=True, timeout=self.timeout)
        self._rota_financeira(caminho, numero)
        # Confere o documento, a conta e o botão no mesmo evento que o aciona.
        confirmado = botao.evaluate(r"""(b,[origem,caminho,numero,conta]) => {
            const url = new URL(location.href);
            const agencias = [...document.querySelectorAll('.px-agency-name')].filter(
                e=>e.getBoundingClientRect().height && getComputedStyle(e).visibility==='visible');
            const normal = s=>s.trim().split(/\s+/u).join(' ').toLocaleLowerCase('pt-BR');
            const r = b.getBoundingClientRect(), alvo = document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
            if (url.origin!==origem || url.pathname!==caminho || url.searchParams.getAll('n').length!==1 ||
                url.searchParams.get('n')!==numero || agencias.length!==1 ||
                normal(agencias[0].innerText)!==normal(conta) || !b.contains(alvo) || b.matches(':disabled')) return false;
            b.click();
            return true;
        }""", [self.origem, caminho, numero, self.conta])
        if not confirmado:
            raise PaxProErro("O alvo do aviso financeiro mudou antes da confirmação.")

    def _abrir_financeiro(self, caminho, numero, antes_de_confirmar):
        p = self.pagina
        # A interface carrega os dados da venda neste GET normal. Totais iniciais podem ser zero.
        esperado = self.origem + "/api/sale/" + numero
        aviso = p.get_by_text("Salvar esta venda resultará no seu fechamento. Deseja continuar?", exact=True)
        sucesso = p.get_by_text("Venda salva com sucesso. Caso necessite alterar esta venda, cancele todos os títulos.", exact=True)
        painel = p.locator("article.payment-panel" if caminho.endswith("finalize") else "article.provider-panel")
        with p.expect_response(lambda r: r.url.split("?")[0] == esperado and r.request.method == "GET",
                               timeout=self.timeout) as consulta:
            resp = p.goto(self.origem + caminho + "?n=" + numero, wait_until="domcontentloaded")
            if resp is None or not resp.ok:
                raise PaxProErro("A página financeira não carregou.")
            self._rota_financeira(caminho, numero)
            painel.or_(aviso).or_(sucesso).filter(visible=True).first.wait_for()
            if aviso.is_visible():
                self._confirmar_navegacao(aviso, caminho, numero, antes_de_confirmar)
                painel.or_(sucesso).filter(visible=True).first.wait_for()
            if sucesso.is_visible():
                self._confirmar_aviso(sucesso)
        if not consulta.value.ok or consulta.value.finished():
            raise PaxProErro("A consulta financeira da venda ficou inconclusiva.")
        self._rota_financeira(caminho, numero)
        return painel, consulta.value

    def _total_da_consulta(self, resposta, lado, alvo):
        # Somente a resposta GET que a própria página abriu. Nenhuma requisição adicional.
        try:
            dados = resposta.json()
            item, = dados["itens"]
            if (str(dados["number"]) != alvo.numero or dados["name"] != alvo.titulo
                    or item["booking"] != alvo.localizador):
                raise PaxProErro("Os dados recebidos pelo financeiro pertencem a outra venda.")
            if lado == "cliente":
                colecoes = [dados["installmentPayment"], dados["directFranchiseProviderPaymentInstallments"]]
                total = dados["totalLiquidValue"]
            else:
                colecoes = [item["providerInstallments"], item["directProviderPaymentInstallments"],
                            dados["commissionInstallmentPayment"], dados["franchisePackageProviderInstallmentPayment"],
                            dados["royaltiesInstallmentPayment"]]
                total = item["totalProvider"]
            if any(not isinstance(c, list) or any(not isinstance(p, dict) or not p for p in c) for c in colecoes):
                raise PaxProErro("As listas de parcelas recebidas estão ilegíveis.")
            if type(total) not in (int, float):
                raise ValueError
            centavos = Decimal(str(total)) * 100
            if not centavos.is_finite() or centavos < 0 or centavos != int(centavos):
                raise ValueError
            return int(centavos), sum(len(c) for c in colecoes)
        except (ValueError, TypeError, KeyError):
            raise PaxProErro("Os dados financeiros recebidos pela página estão incompletos.") from None

    def financeiros(self, numero: str, *, antes_de_confirmar=None) -> Financeiros:
        # As duas rotas pertencem à interface autenticada. Nunca alteramos títulos ou parcelas.
        alvo = self.estado_item(numero).recibo
        lados = []
        for lado, caminho in (("cliente", "/sale/finalize"), ("fornecedor", "/sale/provider")):
            try:
                painel, resposta = self._abrir_financeiro(caminho, numero, antes_de_confirmar)
                total, parcelas = self._total_da_consulta(resposta, lado, alvo)
                seletor = (".payment-panel .sale-liquid-total" if lado == "cliente"
                           else ".provider-panel .payment-summary .payment-total-price")
                self.pagina.wait_for_function(r"""([seletor,url,total])=>{
                    const requisicoes = performance.getEntriesByName(url,'resource');
                    const campo = document.querySelector(seletor);
                    const hora = window.__renderFinanceiro?.get(campo);
                    const centavos = campo?.innerText.trim().replace(/[.,]/g,'').replace(/^0+(?=\d)/,'');
                    return requisicoes.length===1 && requisicoes[0].responseEnd>0 &&
                        hora>requisicoes[0].responseEnd && centavos===total;
                }""", arg=[seletor, resposta.url, str(total)], timeout=self.timeout)
                financeiro = self._ler_financeiro(painel, lado, alvo, total, parcelas)
                self._rota_financeira(caminho, numero)
                lados.append(financeiro)
                if lado == "cliente" and financeiro.situacao == "bloqueado":
                    lados.append(Financeiro(False, None, None, None))
                    break
            except (BrowserError, AssertionError, PaxProErro):
                lados.append(Financeiro(False, None, None, None))
                # Uma tela ou alvo desconhecido impede confirmar outro aviso de navegação.
                if lado == "cliente":
                    lados.append(Financeiro(False, None, None, None))
                    break
        return Financeiros(*lados)

    def _ler_financeiro(self, painel, lado, alvo, total_esperado, parcelas):
        cliente = lado == "cliente"
        cabecalho = "Pagamento Cliente Agência" if cliente else "Títulos do fornecedor"
        if _normal(painel.locator(":scope > header:visible").inner_text()) != _normal(cabecalho):
            raise PaxProErro("O cabeçalho financeiro diverge do esperado.")
        artigo = painel.locator("section.payment-section" if cliente else "article.provider-installments")
        artigo.first.wait_for()
        if artigo.count() != 1:
            raise PaxProErro("A região financeira da hospedagem não é única.")
        resumo = artigo.locator(".payment-summary:visible")
        resumo.get_by_text(re.compile(r"^" + ("sumário" if cliente else "resumo fornecedor") + r"\s*\(brl\)$", re.I)).wait_for()

        def valor(seletor, rotulo):
            campo = resumo.locator(seletor + ":visible")
            texto = campo.inner_text().strip()
            if _normal(campo.locator("xpath=..").inner_text()) != _normal(rotulo + " " + texto):
                raise PaxProErro("Rótulo do total financeiro ilegível.")
            return _dinheiro(texto)

        if cliente:
            titulos = valor(".installment-total", "Total de títulos")
            pago = valor(".payment-total-paid", "Valor pago")
            liquido = valor(".sale-liquid-total", "Total líquido")
            restante = valor(".payment-remaining", "Valor restante")
            regiao = artigo.locator(".payment-items")
            regiao.wait_for(state="attached")
            # No PaxPro, o contêiner vazio ocupa a largura da coluna e tem altura zero.
            if not regiao.evaluate("""e => e.getBoundingClientRect().width > 0 &&
                    getComputedStyle(e).visibility === 'visible' && e.checkVisibility({opacityProperty:true})"""):
                raise PaxProErro("A região de títulos do cliente não está exibida.")
            linhas = regiao.locator(":scope > *").count()
            if linhas == 0 and regiao.text_content().strip():
                raise PaxProErro("Conteúdo não reconhecido na área de títulos do cliente.")
        else:
            titulos = valor(".provider-installment-total", "Títulos")
            pago = valor(".provider-total-paid", "Pago")
            liquido = valor(".payment-total-price", "Fornecedor")
            restante = valor(".provider-installment-value-remaining", "Restante")
            topo = artigo.locator(".top-provider:visible")
            reserva = topo.locator("label.installment-provider-sale-item:visible").inner_text()
            if _normal(reserva) != _normal("Diária de hospedagem - Reserva " + alvo.localizador):
                raise PaxProErro("O financeiro do fornecedor diverge da reserva.")
            # Mesmo sem títulos, o PaxPro exibe um bloco com três rótulos e o botão de adicionar.
            vazio = topo.evaluate("""e => {
                const filhos = (n, ...seletores) => n.children.length === seletores.length &&
                    ![...n.childNodes].some(c=>c.nodeType===Node.TEXT_NODE && c.textContent.trim()) &&
                    seletores.every((s,i)=>n.children[i].matches(s) && n.children[i].getClientRects().length);
                if (!filhos(e,'.provider-installments-container','div.grid-100.tablet-grid-100.mobile-grid-100','.add-payment-item')) return false;
                const [lista, espaco, adicionar] = e.children;
                if (!filhos(lista,'div') || !filhos(lista.firstElementChild,
                    'label.installment-provider-name','label:not([class])','label.installment-provider-sale-item')) return false;
                return [...lista.firstElementChild.children].every(l=>l.childElementCount===0) &&
                    !espaco.childElementCount && !espaco.textContent.trim() && filhos(adicionar,'button.new-title');
            }""")
            linhas = 0 if vazio else None
        if parcelas:
            linhas = max(linhas or 0, parcelas)
        return Financeiro(total_esperado == liquido == restante + titulos, linhas, titulos, pago)

    def _alvo_atual(self, r: Recibo, desabilitado: bool, reabrir: bool):
        e = self.estado_item(r.numero)
        if (e.desabilitado != desabilitado or e.reabrir != reabrir
                or e.recibo.model_copy(update={"digest": r.digest}) != r
                or (not desabilitado and e.recibo.digest != r.digest)):
            raise PaxProErro("O alvo ou o estado da hospedagem mudou antes do comando.")
        return self.pagina.locator("article.new-sale-item:not(.empty-item)")

    def _confirmar_na_venda(self, r, mensagem):
        aviso = self.pagina.get_by_text(mensagem, exact=True)
        aviso.wait_for(timeout=self.timeout)
        self.conferir_conta()
        if self._numero_na_ficha() != r.numero or self.pagina.locator("#sale-name").input_value() != r.titulo:
            raise PaxProErro("A confirmação não pertence à venda aprovada.")
        self._confirmar_aviso(aviso)

    def remover_viajante(self, recibo: Recibo) -> None:
        item = self._alvo_atual(recibo, False, False)
        item.locator("button.remove-traveller:visible").click()
        self._confirmar_na_venda(recibo, "Deseja realmente remover este item?")
        item.get_by_role("heading", name="Contato desabilitado, reabilitar?", exact=True).wait_for()

    def cancelar_item(self, recibo: Recibo) -> None:
        item = self._alvo_atual(recibo, True, False)
        item.locator('header img[title="Cancelar"]:visible').click()
        self._confirmar_na_venda(recibo, "O cancelamento deste item de venda permitirá a re-importação de itens importados nesta venda, se for o caso.")
        item.locator('header img[title="Reabrir"]:visible').wait_for()

    def salvar_cancelamento(self, recibo: Recibo) -> None:
        self._alvo_atual(recibo, True, True)
        self.pagina.get_by_role("button", name=re.compile("^Salvar venda$", re.I)).click()
        fechamento = "Salvar esta venda resultará no seu fechamento. Deseja continuar?"
        aviso = self.pagina.get_by_text(fechamento, exact=True)
        sucesso = self.pagina.get_by_text("Venda salva com sucesso.", exact=True)
        aviso.or_(sucesso).filter(visible=True).wait_for(timeout=self.timeout)
        if aviso.is_visible():
            self._confirmar_na_venda(recibo, fechamento)
        self._confirmar_aviso(sucesso)
