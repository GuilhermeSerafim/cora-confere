# Consultar o coordenador do Cora Confere

A frente executa `consultar_coordenador.py` no ambiente do projeto. O receptor guarda a pergunta no PC e pode avisar uma conversa local existente do Codex. O coordenador lê a pergunta, decide e registra a resposta. Cada consulta recebe um UUID. Os dois scripts usam a biblioteca padrão do Python 3.10 ou posterior.

## Preparar o PC

1. Na raiz do projeto, crie um token para o receptor no PowerShell. Para as próximas sessões, guarde o valor no gerenciador de segredos usado pelo projeto. Disponibilize o mesmo valor como `COORDENADOR_TOKEN` ao processo da frente na nuvem. A chave de autenticação do Tailscale tem outra função.

   ```powershell
   $env:COORDENADOR_TOKEN = python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. Inicie o receptor com o UUID da conversa do coordenador. Com `--thread`, o receptor usa `codex queue --resume` para enviar um aviso com o ID da consulta àquela conversa. Para acompanhar por terminal, omita `--thread`.

   ```powershell
   python scripts/coordenador_local.py servir --thread "UUID-DA-CONVERSA"
   ```

3. Em outro terminal no mesmo PC, disponibilize o receptor na sua rede privada. O comando mostra a URL HTTPS a usar como `COORDENADOR_URL` na nuvem. Mantenha os dois processos abertos enquanto a frente espera. Use Ctrl+C para encerrá-los. [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve)

   ```powershell
   & "$env:ProgramFiles/Tailscale/tailscale.exe" serve --https=8736 http://127.0.0.1:8737
   ```

## Consultar a partir de uma frente

O ambiente da frente precisa conter o script do cliente, ter acesso à URL privada e receber `COORDENADOR_URL` e `COORDENADOR_TOKEN`. O ID aparece na saída de diagnóstico assim que a consulta começa. A resposta sai na saída padrão.

```sh
python scripts/consultar_coordenador.py "Qual público devo priorizar nesta rodada?"
```

O cliente aguarda três minutos por padrão. Para consultar uma resposta mais tarde, reutilize o ID. Se a primeira tentativa caiu antes da confirmação de recebimento, repita também a pergunta original com o mesmo ID.

```sh
python scripts/consultar_coordenador.py --id UUID-DA-CONSULTA --espera 60
```

## Responder pelo PC

A conversa avisada recebe os comandos com os caminhos do PC e o ID correto. Para operar pelo terminal na raiz do projeto:

```powershell
python scripts/coordenador_local.py pendentes
python scripts/coordenador_local.py responder UUID-DA-CONSULTA "Priorize as agências de viagens."
```

Se o Codex não conseguir retomar a conversa, a pergunta fica em `pendentes`. As perguntas e respostas sobrevivem ao reinício do receptor em `~/.codex/consultas/cora-confere.sqlite3`. A frente consegue enviar uma pergunta e consultar a resposta pelo ID. A listagem e o registro das respostas são comandos locais.
