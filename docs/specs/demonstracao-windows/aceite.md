# Aceite da demonstração no Windows

**Criação e cancelamento verificados em 08/12/2026, no Windows 11, versão 0.1.0.** A confirmação fictícia de Teste Verbena gerou a venda **132**, localizador `TST-9AE7A206EA`, título **TESTE TST-9AE7A206EA**. O histórico final do PaxPro mostra **CANCELADA**.

| Etapa | Ação na apresentação | O que conferir |
| --- | --- | --- |
| 1. Criar | Colar uma confirmação fictícia de uma hospedagem com um viajante e localizador novo. Revisar os dados extraídos e aprovar o lançamento. | O aplicativo exibe o número atribuído. No PaxPro, existe uma única venda com os dados aprovados. Guardar o número desta execução. [Critérios de DEMO-01](../criar-venda-hospedagem/spec.md) |
| 2. Cancelar | Solicitar pelo aplicativo o cancelamento da **mesma venda**, no caso sem títulos financeiros. | O aplicativo informa a conclusão após conferir no PaxPro o mesmo número, título de teste e status **CANCELADA**. [Critérios de DEMO-02](../cancelar-venda-de-teste/spec.md) |

## Evidência do produto instalado

O instalador por usuário criou o atalho **Iniciar → PaxPro Demo**. Ele abriu a conversa e o Chromium distribuído com o aplicativo em `%LOCALAPPDATA%\Programs\PaxProDemo`. O processo foi iniciado fora do checkout, com apenas os diretórios do Windows no PATH e apontando o cache externo de navegadores para um caminho inexistente. A configuração privada existente no PC foi preservada.

### Criação e reabertura

Antes do envio, a busca pelo localizador retornou zero cartões. Na janela, a API de IA leu o texto colado e o resumo mostrou uma hospedagem de 15 a 17/02/2027, duas diárias, **Cativa Operadora**, **Ibis Styles Goiania Marista**, quarto **Double**, categoria **Standard**, regime **Café da Manhã** e valores zerados em reais. Teste Verbena constava como hóspede e compradora prevista. Após **Pode lançar**, a janela confirmou a venda 132 e Teste Verbena como compradora. Uma busca independente retornou um único cartão para o localizador, e a reabertura pelo número conferiu hotel, datas, hóspede e comprador. [Recibo no aplicativo](imagens/criacao-132-app.png) · [Cartão ativo no PaxPro](imagens/criacao-132-paxpro.png)

### Cancelamento da venda 132

A primeira instalação pausou ao ler o estado ativo **Ainda não embarcado**. O instalador corrigido reconheceu esse estado. Após reinstalar e abrir pelo mesmo atalho, reapresentamos o texto original. A conversa reconheceu a hospedagem já cadastrada e recuperou o recibo da 132 a partir do registro local e da ficha no PaxPro. A execução teve uma única criação.

Na conversa, **Cancele essa venda** abriu a revisão com número, título, hóspede, hotel, datas e localizador. Ao receber **Sim, pode cancelar a venda 132.**, o aplicativo reapresentou a pergunta. Com a resposta **Sim**, conferiu os dois financeiros sem títulos, cancelou a hospedagem e obteve sucesso no salvamento final. A conversa confirmou **Venda 132 conferida no histórico: CANCELADA**. Uma busca independente pelo número retornou o mesmo título e status. [Conversa no aplicativo instalado](imagens/cancelamento-132-app.png) · [Cartão cancelado no PaxPro](imagens/cancelamento-132-paxpro.png)

O instalador 0.1.0 que cancelou a venda tinha SHA-256 `71927D59269E83444182A4238E508D44ED6185E660B0BDBED1D4398C42A4FBB8`. O recibo de criação foi obtido antes da reinstalação. A identificação da duplicata e o cancelamento foram verificados após a reinstalação. Os ensaios históricos dos playbooks estão nas especificações de [criação](../criar-venda-hospedagem/spec.md) e [cancelamento](../cancelar-venda-de-teste/spec.md).

### Correção de recuperação de recibos na versão 0.1.1

O aplicativo passa a registrar, na conclusão de uma criação, o hash da identidade conferida do item, do viajante e do contato. Ao reapresentar o e-mail, uma mudança de posição do item ou de um desses identificadores mantém a venda como duplicata informativa. O mesmo vale para criações anteriores que não registraram essa identidade. As capturas da venda 132 acima documentam a execução com a versão 0.1.0.

Ao receber uma nova confirmação, a conversa invalida o recibo anterior. O teste integrado com duas vendas simuladas verificou que, ao concluir a segunda sem um identificador de contato, o pedido de cancelamento deixa a primeira venda intacta. Reapresentar a confirmação original ainda recupera o recibo da primeira venda quando a identidade confere.

**Entrega 0.1.1.** O instalador `dist\PaxProDemo-Setup.exe` tem 284.487.956 bytes e SHA-256 `0C77CCD3309114E10A24D6116A4A0D7A143A3DD9257E7BAB0E904AEEE30AF1D4`. A suíte passou com 214 testes. Em 08/12/2026, a reinstalação por usuário preservou a configuração privada. O atalho **Iniciar → PaxPro Demo** abriu o Chromium incluído e a conversa autenticada exibiu a mensagem para colar uma confirmação. Encerramos a janela nesse ponto. A leitura do diário antes e depois confirmou as mesmas duas operações concluídas da venda 132. [Abertura pelo atalho na versão 0.1.1](imagens/abertura-0.1.1.png)

## Avaliação pela agência

Depois de assistir à demonstração, Gil avalia se a rotina resolve seu trabalho e quais ajustes seriam necessários. A planilha mensal fica fora da demo. Os tipos de venda cobertos pelo piloto pago e as condições de gravação automática dependem de acordo com a agência. [Perguntas da descoberta](../../context/perguntas-e-resultados.md) · [Condições comerciais apresentadas](../../context/proposta-inicial-paxpro.md#condições-comerciais-apresentadas)
