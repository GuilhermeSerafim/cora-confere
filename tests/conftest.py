import json

import httpx2 as httpx
import pytest
from openai import OpenAI


@pytest.fixture
def cliente_ia():
    clientes = []

    def construir(resultado=None, *, status="completed", recusa=False, indisponivel=False):
        chamadas = []

        def responder(requisicao):
            chamadas.append(json.loads(requisicao.content))
            saida = resultado(chamadas[-1]) if callable(resultado) else resultado
            if indisponivel:
                raise httpx.ConnectError("segredo-simulado", request=requisicao)
            conteudo = (
                {"type": "refusal", "refusal": "segredo-simulado"}
                if recusa
                else {"type": "output_text", "text": json.dumps(saida), "annotations": []}
            )
            return httpx.Response(200, json={
                "id": "resp_teste",
                "object": "response",
                "created_at": 0,
                "model": "modelo-teste",
                "status": status,
                "output": [{
                    "id": "msg_teste", "type": "message", "role": "assistant",
                    "status": status, "content": [conteudo],
                }],
                "parallel_tool_calls": False,
                "tool_choice": "none",
                "tools": [],
            })

        cliente = OpenAI(
            api_key="chave-ficticia",
            http_client=httpx.Client(transport=httpx.MockTransport(responder)),
            max_retries=0,
        )
        clientes.append(cliente)
        return cliente, chamadas

    yield construir
    for cliente in clientes:
        cliente.close()
