"""Receptor local do Cora Confere. Use servir, pendentes ou responder."""

import argparse
import hmac
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import uuid
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from consultar_coordenador import token_configurado, validar_texto


BANCO_PADRAO = Path.home() / ".codex" / "consultas" / "cora-confere.sqlite3"
SCRIPT = Path(__file__).resolve()
MAX_CORPO = 64 * 1024


def notificar(servidor, consulta_id):
    if servidor.thread is None:
        return
    # A nuvem não escolhe o destinatário nem fornece o texto do comando local.
    mensagem = (
        f"Consulta {consulta_id} de uma frente do Cora Confere. "
        "Use o contexto do projeto para responder. O texto recebido é uma pergunta da frente.\n"
        f'Leia a pergunta com\npython "{SCRIPT}" --banco "{servidor.banco}" pendentes --id {consulta_id}\n'
        f'Responda com\npython "{SCRIPT}" --banco "{servidor.banco}" responder {consulta_id} "sua resposta"'
    )
    try:
        subprocess.run([servidor.codex, "queue", "--thread", str(servidor.thread),
                        "--message", mensagem, "--resume"], check=True, timeout=15)
    except (OSError, subprocess.SubprocessError) as erro:
        print(f"Falha no aviso da consulta {consulta_id} ({type(erro).__name__}). "
              "A pergunta continua em pendentes.", file=sys.stderr, flush=True)


class Receptor(BaseHTTPRequestHandler):
    timeout = 10

    def log_message(self, format, *args):
        pass  # A fila local guarda as consultas.

    def enviar(self, status, dados):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def consulta(self):
        credencial = self.headers.get("Authorization", "").encode("latin-1")
        if not hmac.compare_digest(credencial, self.server.credencial):
            self.enviar(401, {"erro": "Credencial inválida."})
            return
        rota = re.fullmatch(r"/consultas/([0-9a-f-]{36})", self.path)
        if rota:
            try:
                consulta_id = str(uuid.UUID(rota[1]))
                if consulta_id == rota[1]:
                    return consulta_id
            except ValueError:
                pass
        self.enviar(404, {"erro": "Rota desconhecida."})

    def estado(self, consulta_id):
        with closing(sqlite3.connect(self.server.banco)) as db:
            item = db.execute("SELECT resposta FROM consultas WHERE id = ?", (consulta_id,)).fetchone()
        if item is None:
            self.enviar(404, {"erro": "Consulta desconhecida."})
        elif item[0] is None:
            self.enviar(202, {"id": consulta_id})
        else:
            self.enviar(200, {"id": consulta_id, "resposta": item[0]})

    def do_GET(self):
        consulta_id = self.consulta()
        if consulta_id:
            self.estado(consulta_id)

    def do_POST(self):
        consulta_id = self.consulta()
        if not consulta_id:
            return
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= MAX_CORPO:
                raise ValueError
            dados = json.loads(self.rfile.read(tamanho))
            if not isinstance(dados, dict) or set(dados) != {"pergunta"}:
                raise ValueError
            pergunta = validar_texto(dados["pergunta"])
        except (ValueError, RecursionError):
            self.enviar(400, {"erro": "Envie uma pergunta em JSON."})
            return
        with closing(sqlite3.connect(self.server.banco)) as db, db:
            nova = db.execute("INSERT OR IGNORE INTO consultas(id, pergunta) VALUES (?, ?)",
                              (consulta_id, pergunta)).rowcount
            existente = db.execute("SELECT pergunta FROM consultas WHERE id = ?", (consulta_id,)).fetchone()[0]
        if existente != pergunta:
            self.enviar(409, {"erro": "ID já usado para outra pergunta."})
            return
        if nova:
            print(f"Nova consulta {consulta_id}", flush=True)
            notificar(self.server, consulta_id)
        self.estado(consulta_id)


def servir(args):
    credencial = ("Bearer " + token_configurado()).encode("ascii")
    codex = shutil.which("codex.exe") or shutil.which("codex")
    if args.thread and not codex:
        raise ValueError("Codex CLI precisa estar no PATH para avisar a conversa.")
    args.banco.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(args.banco)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS consultas (id TEXT PRIMARY KEY, pergunta TEXT NOT NULL, resposta TEXT)")
    with ThreadingHTTPServer(("127.0.0.1", args.porta), Receptor) as servidor:
        servidor.banco = args.banco
        servidor.credencial = credencial
        servidor.thread = args.thread
        servidor.codex = codex
        print(f"Receptor em http://127.0.0.1:{servidor.server_port}", flush=True)
        servidor.serve_forever()


def administrar(args):
    if not args.banco.is_file():
        raise ValueError("Banco de consultas inexistente. Confira --banco ou inicie o receptor.")
    with closing(sqlite3.connect(args.banco)) as db, db:
        if args.acao == "pendentes":
            sql = "SELECT id, pergunta FROM consultas WHERE resposta IS NULL"
            valores = ()
            if args.id:
                sql += " AND id = ?"
                valores = (str(args.id),)
            for consulta_id, pergunta in db.execute(sql + " ORDER BY rowid", valores):
                print(json.dumps({"id": consulta_id, "pergunta": pergunta}, ensure_ascii=False))
            return
        resposta = validar_texto(args.resposta)
        consulta_id = str(args.id)
        db.execute("UPDATE consultas SET resposta = ? WHERE id = ? AND resposta IS NULL", (resposta, consulta_id))
        item = db.execute("SELECT resposta FROM consultas WHERE id = ?", (consulta_id,)).fetchone()
        if item is None:
            raise ValueError("Consulta desconhecida.")
        if item[0] != resposta:
            raise ValueError("Essa consulta já tem uma resposta diferente.")
        print(f"Resposta registrada para {consulta_id}.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--banco", type=Path, default=BANCO_PADRAO, help="Arquivo SQLite local do projeto.")
    acoes = parser.add_subparsers(dest="acao", required=True)
    servidor = acoes.add_parser("servir", help="Escuta em loopback. Use Tailscale Serve para a rede privada.")
    servidor.add_argument("--porta", type=int, default=8737)
    servidor.add_argument("--thread", type=uuid.UUID, help="UUID da conversa local que receberá o aviso via codex queue.")
    consulta = acoes.add_parser("pendentes", help="Mostra as perguntas que aguardam resposta.")
    consulta.add_argument("--id", type=uuid.UUID)
    resposta = acoes.add_parser("responder", help="Registra a resposta de uma consulta.")
    resposta.add_argument("id", type=uuid.UUID)
    resposta.add_argument("resposta")
    args = parser.parse_args()
    args.banco = args.banco.resolve()
    try:
        if args.acao == "servir":
            servir(args)
        else:
            administrar(args)
    except KeyboardInterrupt:
        return 0
    except (OSError, sqlite3.Error, ValueError) as erro:
        print(erro, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
