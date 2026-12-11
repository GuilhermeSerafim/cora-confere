"""Exercita as duas pontas sem usar a tailnet nem uma conversa real do Codex."""

import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from types import SimpleNamespace
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ConsultasDoCoordenador(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.ambiente = dict(os.environ, COORDENADOR_TOKEN=secrets.token_urlsafe(32),
                             PYTHONUTF8="1", NO_PROXY="127.0.0.1")
        self.local = [sys.executable, "-B", str(SCRIPTS / "coordenador_local.py"),
                      "--banco", str(Path(pasta.name) / "fila.sqlite3")]
        self.frente = [sys.executable, "-B", str(SCRIPTS / "consultar_coordenador.py")]
        servidor = self.iniciar(self.local + ["servir", "--porta", "0"])
        linha = servidor.stdout.readline().strip()
        self.assertTrue(linha.startswith("Receptor em http://127.0.0.1:"), linha)
        self.ambiente["COORDENADOR_URL"] = linha.split()[-1]

    def iniciar(self, comando):
        processo = subprocess.Popen(comando, env=self.ambiente, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, encoding="utf-8")

        def encerrar():
            if processo.poll() is None:
                processo.kill()
            processo.communicate(timeout=10)

        self.addCleanup(encerrar)
        return processo

    def executar(self, comando, codigo=0):
        p = subprocess.run(comando, env=self.ambiente, capture_output=True, encoding="utf-8", timeout=15)
        self.assertEqual(p.returncode, codigo, p.stderr)
        return p

    def test_frentes_recebem_as_proprias_respostas(self):
        ids = [str(uuid.uuid4()), str(uuid.uuid4())]
        perguntas = ["Qual público?", "Qual métrica?"]
        respostas = ["Agências de viagens.", "Pedidos de demonstração."]
        frentes = [self.iniciar(self.frente + ["--id", i, p]) for i, p in zip(ids, perguntas)]
        limite = time.monotonic() + 15
        while time.monotonic() < limite:
            linhas = self.executar(self.local + ["pendentes"]).stdout.splitlines()
            if len(linhas) == 2:
                break
            time.sleep(0.1)
        recebidas = [json.loads(linha) for linha in linhas]
        self.assertEqual({r["id"]: r["pergunta"] for r in recebidas}, dict(zip(ids, perguntas)))
        for i, resposta in reversed(list(zip(ids, respostas))):
            self.executar(self.local + ["responder", i, resposta])
        for frente, resposta in zip(frentes, respostas):
            saida, erro = frente.communicate(timeout=10)
            self.assertEqual(frente.returncode, 0, erro)
            self.assertEqual(saida.strip(), resposta)

    def test_retomada_conflitos_e_autenticacao(self):
        i = str(uuid.uuid4())
        self.executar(self.frente + ["--espera", "1", "--id", i, "Qual público?"], codigo=2)
        self.executar(self.local + ["responder", i, "Agências"])
        self.assertEqual(self.executar(self.frente + ["--id", i]).stdout.strip(), "Agências")
        self.assertEqual(self.executar(self.frente + ["--id", i, "Qual público?"]).stdout.strip(), "Agências")
        self.assertIn("409", self.executar(self.frente + ["--id", i, "Qual prazo?"], codigo=1).stderr)
        self.executar(self.local + ["responder", i, "Outra resposta"], codigo=1)
        self.ambiente["COORDENADOR_TOKEN"] = secrets.token_urlsafe(32)
        self.assertIn("401", self.executar(self.frente + ["--id", i], codigo=1).stderr)


class AvisoAoCoordenador(unittest.TestCase):
    def test_aviso_usa_a_conversa_local_e_o_id_da_consulta(self):
        with patch.object(sys, "path", [str(SCRIPTS), *sys.path]):
            import coordenador_local

        thread = uuid.uuid4()
        consulta_id = str(uuid.uuid4())
        servidor = SimpleNamespace(thread=thread, codex="codex", banco=Path("banco de teste"))
        with patch.object(coordenador_local.subprocess, "run") as executar:
            coordenador_local.notificar(servidor, consulta_id)
        comando = executar.call_args.args[0]
        self.assertEqual(comando[:5], ["codex", "queue", "--thread", str(thread), "--message"])
        self.assertIn(f"pendentes --id {consulta_id}", comando[5])
        self.assertIn(f"responder {consulta_id}", comando[5])
        self.assertEqual(comando[6:], ["--resume"])


if __name__ == "__main__":
    unittest.main()
