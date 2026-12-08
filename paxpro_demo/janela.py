"""Janela Tk. Somente o trabalhador acessa o navegador, o registro e a IA."""
from collections.abc import Callable
from queue import Empty, Queue
from threading import Event, Thread
import tkinter as tk
from tkinter import ttk

from .config import ConfigInvalida
from .conversa import Conversa, aviso, pediu_retomada
from .modelos import Turno


TITULO = "PaxPro · Assistente de hospedagem"
_RETOMADA = " Escreva “retomar” para tentar novamente."


def texto_do_turno(turno: Turno) -> str:
    return "\n".join(t for t in (turno.mensagem, turno.pergunta) if t)


def _trabalhar(factory, entradas, saidas, fechar):
    conversa = None

    def conectar():
        nonlocal conversa
        try:
            nova = factory()
            try:
                inicio = nova.iniciar()
            except Exception:
                nova.fechar()
                raise
            conversa = nova
            return inicio
        except ConfigInvalida as erro:
            return aviso(str(erro) + _RETOMADA)
        except Exception:
            return aviso("Não consegui iniciar a sessão. Confira a configuração da agência e o navegador." + _RETOMADA)

    try:
        saidas.put((None, conectar()))
        while not fechar.is_set():
            try:
                texto, revisao = entradas.get(timeout=0.6)
            except Empty:
                if conversa:
                    try:
                        observado = conversa.observar_janela()
                    except Exception:
                        observado = conversa.interromper("Não consegui consultar a janela do PaxPro.")
                    if observado:
                        saidas.put((None, observado))
                continue
            if fechar.is_set():
                break
            if conversa:
                if conversa.pode_exibir(texto):
                    saidas.put((texto, None))
                try:
                    turno = conversa.enviar(texto, revisao)
                except Exception:
                    turno = conversa.interromper("A conferência da operação foi interrompida.")
            elif pediu_retomada(texto):
                turno = conectar()
            else:
                turno = aviso("A sessão precisa ser iniciada." + _RETOMADA)
            saidas.put((None, turno))
    except Exception:
        saidas.put((None, aviso("O atendimento foi interrompido. Feche e abra o aplicativo para conferir as pendências.")))
    finally:
        if conversa:
            conversa.fechar()


def abrir_janela(conversa_factory: Callable[[], Conversa]) -> None:
    raiz = tk.Tk()
    raiz.title(TITULO)
    raiz.geometry("840x730")
    raiz.minsize(530, 400)
    raiz.configure(bg="#edf3f1")
    area = tk.Frame(raiz, bg="#edf3f1", padx=22, pady=16)
    area.pack(fill="both", expand=True)
    area.columnconfigure(0, weight=1)
    area.rowconfigure(1, weight=1)
    tk.Label(area, text="Conversa de hospedagem", font=("Segoe UI", 17, "bold"), fg="#164039",
             bg="#edf3f1").grid(row=0, column=0, sticky="w", pady=(0, 9))

    painel = tk.Frame(area, bg="white")
    painel.grid(row=1, column=0, sticky="nsew")
    historico = tk.Text(painel, wrap="word", state="disabled", font=("Segoe UI", 11),
                        padx=16, pady=12, relief="flat", foreground="#1b322f")
    barra = ttk.Scrollbar(painel, orient="vertical", command=historico.yview)
    historico.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    historico.pack(fill="both", expand=True)
    historico.tag_configure("autor", font=("Segoe UI", 10, "bold"), foreground="#336361", spacing1=4)
    historico.tag_configure("pergunta", font=("Segoe UI", 11, "bold"), foreground="#134e43", spacing1=3)
    historico.tag_configure("anterior", foreground="#596561", font=("Segoe UI", 11, "italic"))

    estado = tk.StringVar(value="Iniciando a sessão no PaxPro…")
    tk.Label(area, textvariable=estado, anchor="w", bg="#edf3f1", fg="#355b54",
             font=("Segoe UI", 10)).grid(row=2, column=0, sticky="ew", pady=(6, 3))
    campo = tk.Text(area, wrap="word", height=4, font=("Segoe UI", 12), padx=12, pady=8,
                    relief="flat", highlightthickness=1, highlightbackground="#79968e", highlightcolor="#267464")
    campo.grid(row=3, column=0, sticky="ew")
    tk.Label(area, text="Enter para enviar   ·   Shift+Enter para nova linha", anchor="w",
             bg="#edf3f1", fg="#48645c", font=("Segoe UI", 9)).grid(row=4, column=0, sticky="ew", pady=(4, 0))

    entradas, saidas = Queue(), Queue()
    encerrar = Event()
    revisao = None
    ocupado = True
    aguarda_soltura = False
    inicio_apresentado = True

    def observar_inicio():
        nonlocal inicio_apresentado
        if not inicio_apresentado and raiz.winfo_viewable() and historico.bbox("inicio_revisao"):
            inicio_apresentado = True

    def apresentar_inicio():
        nonlocal inicio_apresentado
        inicio_apresentado = False
        historico.yview("inicio_revisao -1 lines")
        observar_inicio()

    def acrescentar(autor, mensagem, pergunta=""):
        historico.configure(state="normal")
        if autor == "Assistente" and (anterior := historico.tag_ranges("pergunta")):
            inicio, fim = anterior
            historico.tag_remove("pergunta", inicio, fim)
            historico.tag_add("anterior", inicio, fim)
            historico.insert(inicio, "Revisão anterior · ", "anterior")
        historico.insert("end", autor + "\n", "autor")
        if pergunta:
            historico.mark_set("inicio_revisao", "end-1c")
            historico.mark_gravity("inicio_revisao", "left")
        historico.insert("end", mensagem.removesuffix(pergunta))
        if pergunta:
            historico.insert("end", pergunta, "pergunta")
        historico.insert("end", "\n\n")
        historico.configure(state="disabled")
        if pergunta:
            apresentar_inicio()
        else:
            historico.see("end")

    def enviar(event):
        nonlocal ocupado, aguarda_soltura
        if aguarda_soltura:
            return "break"
        if event.state & 1:  # O binding padrão do Text insere a quebra de linha.
            return None
        texto = campo.get("1.0", "end-1c").strip()
        if texto and not ocupado and not encerrar.is_set() and trabalhador.is_alive():
            pergunta = historico.tag_ranges("pergunta")
            if pergunta:
                fim = f"{pergunta[1]} -1c"
                observar_inicio()
                if not inicio_apresentado or not historico.bbox(fim):
                    apresentar_inicio()
                    estado.set("Confira o resumo atual e role até a pergunta para responder.")
                    aguarda_soltura = True
                    return "break"
            ocupado = True
            entradas.put((texto, revisao))
            campo.delete("1.0", "end")
            estado.set("Conferindo sua mensagem…")
        return "break"

    def soltar_enter(event):
        nonlocal aguarda_soltura
        aguarda_soltura = False

    def receber():
        nonlocal revisao, ocupado
        while True:
            try:
                eco, turno = saidas.get_nowait()
            except Empty:
                break
            if eco:
                acrescentar("Você", eco)
                continue
            acrescentar("Assistente", texto_do_turno(turno), turno.pergunta)
            revisao = turno.revisao
            ocupado = False
            if not encerrar.is_set():
                estado.set("Confira o resumo e responda à pergunta abaixo dele." if turno.pergunta else "Sua mensagem")
                raiz.lift()
                campo.focus_force()
        observar_inicio()
        if encerrar.is_set() and not trabalhador.is_alive():
            raiz.destroy()
        else:
            raiz.after(60, receber)

    def fechar():
        encerrar.set()
        campo.configure(state="disabled")
        estado.set("Encerrando a sessão no PaxPro…")

    campo.bind("<Return>", enviar)
    campo.bind("<KP_Enter>", enviar)
    campo.bind("<KeyRelease-Return>", soltar_enter)
    campo.bind("<KeyRelease-KP_Enter>", soltar_enter)
    raiz.protocol("WM_DELETE_WINDOW", fechar)
    trabalhador = Thread(target=_trabalhar, args=(conversa_factory, entradas, saidas, encerrar),
                         name="PaxPro", daemon=False)
    trabalhador.start()
    raiz.after_idle(campo.focus_force)
    raiz.after(60, receber)
    raiz.mainloop()
