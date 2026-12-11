"""Envia uma pergunta ao coordenador e imprime a resposta. Requer Python 3.10+."""

import argparse
import json
import os
import re
import sys
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


MAX_TEXTO = 4000


def token_configurado():
    token = os.environ.get("COORDENADOR_TOKEN", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,}", token):
        raise ValueError("Configure COORDENADOR_TOKEN com pelo menos 32 caracteres de um token URL-safe.")
    return token


def validar_texto(texto):
    if not isinstance(texto, str) or not 1 <= len(texto.strip()) <= MAX_TEXTO:
        raise ValueError(f"O texto deve ter de 1 a {MAX_TEXTO} caracteres.")
    texto.encode("utf-8")
    return texto.strip()


class SemRedirecionamento(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # A credencial pertence somente ao receptor configurado.


def consultar(args):
    base = os.environ.get("COORDENADOR_URL", "").rstrip("/")
    url = urlsplit(base)
    host = url.hostname or ""
    if (url.scheme not in ("http", "https") or not host or url.username is not None
            or url.path or url.query or url.fragment):
        raise ValueError("Configure COORDENADOR_URL com a URL base do receptor.")
    if url.scheme == "http" and host not in ("127.0.0.1", "localhost") and not host.endswith(".ts.net"):
        raise ValueError("Use HTTPS ou um endereço HTTP privado da tailnet.")
    token = token_configurado()
    consulta_id = args.id or uuid.uuid4()
    endpoint = f"{base}/consultas/{consulta_id}"
    print(f"Consulta {consulta_id}", file=sys.stderr, flush=True)
    cliente = build_opener(SemRedirecionamento())
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    corpo = None
    if args.pergunta is not None:
        corpo = json.dumps({"pergunta": validar_texto(args.pergunta)}).encode()

    limite = time.monotonic() + args.espera
    ultimo_erro = ""
    while (restante := limite - time.monotonic()) > 0:
        pedido = Request(endpoint, data=corpo, headers=headers)
        try:
            with cliente.open(pedido, timeout=min(restante, 15)) as resposta:
                estado = resposta.status
                dados = json.load(resposta)
            if not isinstance(dados, dict) or dados.get("id") != str(consulta_id):
                raise ValueError("O receptor devolveu um ID diferente da consulta.")
            if estado == 200:
                print(validar_texto(dados.get("resposta")))
                return 0
            if estado != 202:
                raise ValueError(f"Resposta inesperada do receptor (HTTP {estado}).")
            corpo = None  # O receptor confirmou a gravação. Agora basta consultar.
            ultimo_erro = ""
        except HTTPError as erro:
            if erro.code not in (502, 503, 504):
                mensagem = {401: "confira COORDENADOR_TOKEN", 404: "consulta ou rota inexistente",
                            409: "esse ID já pertence a outra pergunta"}.get(erro.code, str(erro.reason))
                raise ValueError(f"HTTP {erro.code}: {mensagem}") from erro
            ultimo_erro = f"HTTP {erro.code}"
        except (URLError, TimeoutError, ConnectionError) as erro:
            ultimo_erro = str(erro)
        time.sleep(max(0, min(2, limite - time.monotonic())))
    detalhe = f" Último erro: {ultimo_erro}." if ultimo_erro else ""
    instrucao = "Reenvie a pergunta com" if corpo is not None else "Consulte novamente com"
    print(f"Prazo encerrado.{detalhe} {instrucao} --id {consulta_id}.", file=sys.stderr)
    return 2


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pergunta", nargs="?", help="Pergunta a enviar. Omita para consultar um ID já recebido no PC.")
    parser.add_argument("--id", type=uuid.UUID, help="Retoma uma consulta. Reenviar a mesma pergunta e ID é seguro.")
    parser.add_argument("--espera", type=int, default=180, help="Tempo máximo para aguardar a resposta, em segundos.")
    args = parser.parse_args()
    if args.espera < 1 or (args.pergunta is None and args.id is None):
        parser.error("Informe uma pergunta ou --id e um tempo de espera positivo.")
    try:
        return consultar(args)
    except (OSError, ValueError) as erro:
        print(erro, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
