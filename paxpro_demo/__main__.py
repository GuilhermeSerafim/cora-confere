"""Entrada do aplicativo de conversa da agência."""
from contextlib import ExitStack
import os
from pathlib import Path

from openai import OpenAI
import playwright

from paxpro_demo.config import carregar_config
from paxpro_demo.conversa import Conversa
from paxpro_demo.interpretacao import Interpretador
from paxpro_demo.janela import abrir_janela
from paxpro_demo.paxpro import PaxPro
from paxpro_demo.registro import Registro


def criar_conversa() -> Conversa:
    config = carregar_config()
    if (Path(playwright.__file__).parent / "driver/package/.local-browsers").is_dir():
        os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "0")
    recursos = ExitStack()
    try:
        cliente = recursos.enter_context(OpenAI(api_key=config.chave_api))
        registro = Registro()
        recursos.callback(registro.fechar)
        pax = PaxPro.abrir(config.conta, config.login, config.senha)
        recursos.callback(pax.fechar)
        return Conversa(Interpretador(cliente, config.modelo), pax, registro,
                        segredos=(config.login, config.senha, config.chave_api), fechar_recursos=recursos.close)
    except BaseException:
        recursos.close()
        raise


if __name__ == "__main__":
    abrir_janela(criar_conversa)
