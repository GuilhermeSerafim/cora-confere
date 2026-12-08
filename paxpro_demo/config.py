"""Acesso à configuração privada da demonstração no Windows."""
from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import dotenv_values


class ConfigInvalida(Exception):
    pass


@dataclass(frozen=True, repr=False)
class Config:
    conta: str
    login: str
    senha: str
    chave_api: str
    modelo: str


def carregar_config() -> Config:
    local = os.environ.get("LOCALAPPDATA")
    if not local:
        raise ConfigInvalida("Confira LOCALAPPDATA no Windows.")
    chaves = ("PAXPRO_CONTA", "PAXPRO_LOGIN", "PAXPRO_SENHA", "OPENAI_API_KEY", "OPENAI_MODEL")
    caminho = Path(local) / "PaxProDemo" / ".env"
    try:
        with caminho.open(encoding="utf-8-sig") as arquivo:
            valores = dotenv_values(stream=arquivo, interpolate=False)
    except (OSError, UnicodeError):
        raise ConfigInvalida("Confira o arquivo %LOCALAPPDATA%\\PaxProDemo\\.env e as chaves "
                             + ", ".join(chaves) + ".") from None
    ausentes = [chave for chave in chaves if not (valores.get(chave) or "").strip()]
    if ausentes:
        raise ConfigInvalida("Preencha " + ", ".join(ausentes) + " na configuração privada do PC.")
    return Config(*(valores[chave] for chave in chaves))
