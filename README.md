# Lançamento de hospedagem no PaxPro

A demonstração abre uma conversa e uma janela do PaxPro. Cole uma confirmação fictícia, confira o hóspede, o comprador, as datas e os valores. Ao aprovar a revisão, o aplicativo salva a venda, reabre a ficha e informa o número conferido. [Aceite no Windows](docs/specs/demonstracao-windows/aceite.md)

## Instalar e abrir no Windows

1. Execute `dist\PaxProDemo-Setup.exe` no PC da apresentação. A instalação é por usuário e inclui Python, Chromium e o driver de navegação.
2. Na primeira configuração, abra `%LOCALAPPDATA%\PaxProDemo` no Explorador. Copie `.env.example` para `.env` e preencha nesse arquivo a conta, o login e a senha do PaxPro, a chave da OpenAI e o nome do modelo com suporte a respostas estruturadas. Se o PC já tem o arquivo preenchido, pode seguir direto para o atalho.
3. No menu **Iniciar**, abra **PaxPro Demo**. Aguarde a mensagem para colar uma confirmação. O aplicativo usa a internet para acessar o PaxPro e a API de IA. Mantenha o Chromium aberto durante a apresentação.

O instalador 0.1.2 verificado neste PC tem SHA-256 `1F184D0FCC780513CF3301517B1F917F19EE3B8E82EB4359F6A39435437E1765`. O teste pelo atalho preservou a configuração local e usou a API real para revisar três diárias de R$ 280 e interromper um segundo e-mail com taxa municipal de R$ 30. [Resultados e capturas do aplicativo instalado](docs/specs/demonstracao-windows/aceite.md)

## Apresentar uma reserva

Copie o exemplo abaixo. Para um novo teste, substitua o localizador por um identificador inédito e atualize a emissão. Reutilizar o localizador aciona a conferência de duplicidade.

```text
Confirmação fictícia de hospedagem
Fornecedor: Cativa Operadora
Hotel: Ibis Styles Goiania Marista
Localizador: TST-VERBENA-EXEMPLO
Emissão: 08/12/2026
Entrada: 15/02/2027
Saída: 17/02/2027
Única hóspede: nome Teste, sobrenome Verbena.
Responsável pela compra: a mesma pessoa, nome Teste, sobrenome Verbena.
Acomodação: Double
Categoria: Standard
Regime: Café da Manhã
Tarifa total da estadia: R$ 0,00
Taxas e descontos: R$ 0,00.
```

Cole o texto no campo e pressione **Enter**. Leia o resumo até a pergunta **Posso lançar assim?**. Se os dados estiverem corretos, escreva **Pode lançar** e pressione **Enter**. Guarde o número que aparecer após a conferência. Se houver uma pendência, siga a mensagem na conversa para conferir a mesma venda.

A versão 0.1.2 lê o preço por diária quando o texto também informa o total da hospedagem. Por exemplo, três diárias de R$ 280 e um total declarado de R$ 840 seguem para revisão se as datas conferirem. Observações de check-in podem acompanhar esses dados. Uma taxa municipal cobrada no hotel, um desconto ou uma cobrança de valor indefinido interrompem o lançamento. O exemplo acima mostra como declarar taxas e descontos zerados.

Para demonstrar o cancelamento, escreva **Cancele essa venda** na mesma conversa. Confira o número, o título e os dados da hospedagem e responda **Sim**. O aplicativo verifica os financeiros de cliente e fornecedor e consulta a venda no histórico após o cancelamento.

Se fechar o aplicativo entre as duas etapas, reabra pelo atalho e reapresente os dados finais aprovados, com o mesmo localizador. Se você corrigiu o comprador durante a conversa, inclua o comprador corrigido no texto. Nas criações feitas a partir da versão 0.1.1, o assistente confere esses dados, a ficha e a identidade original do viajante registrada neste PC para recuperar o recibo. Quando a busca encontra várias vendas candidatas, a recuperação automática fica indisponível. Vendas de versões anteriores aparecem como hospedagem já cadastrada. Confira o número exibido antes de pedir o cancelamento.

## Gerar o instalador

Na raiz do checkout, com Python 3.12, NSIS 3 e PowerShell no Windows, execute os comandos abaixo. O parâmetro opcional `-MakeNSIS` aceita o caminho completo do compilador quando ele estiver fora do PATH.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]" PyInstaller==6.22.3
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe -m pytest -q
.\packaging\build.ps1
```

O executável está em `dist\PaxProDemo\PaxProDemo.exe`. Para instalar em outro PC, use `dist\PaxProDemo-Setup.exe`. [Empacotamento do Playwright](https://playwright.dev/python/docs/library#pyinstaller) · [Compilador NSIS](https://nsis.sourceforge.io/Docs/Chapter4.html)

## Documentação

- [Especificações de criação, cancelamento e aceite no Windows](docs/specs/README.md)
- [Procedimento de criação de uma venda de hospedagem](docs/playbooks/criar-venda-hospedagem/criar-venda-hospedagem.md)
- [Decisão de usar IA para ler a confirmação](docs/adr/0001-extrair-confirmacao-com-ia.md)
- [Mapa de Nova venda](docs/paxpro/vendas/nova-venda.md)
- [Procedimento de revisão dos playbooks](docs/playbooks/README.md)
- [Índice da documentação](docs/README.md)
