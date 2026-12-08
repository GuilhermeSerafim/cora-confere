# Registro do teste de criação de uma venda de hospedagem

O procedimento publicado reúne os passos, as telas e a conferência final. Este registro conserva as observações que deram origem ao procedimento. [Criar uma venda de hospedagem no PaxPro](../criar-venda-hospedagem.md)

## Dois ensaios em rascunho · 07/12/2026

A confirmação fictícia trazia **Viajante Exemplo**, localizador `DEMO-HOSP-0712`, emissão em 07/12/2026, acomodação Double, categoria Standard e regime Café da Manhã. A operadora e o hotel eram cadastros existentes, aqui identificados como **Operadora A** e **Hotel A**.

| Ensaio | O que apareceu na tela | Conclusão |
| --- | --- | --- |
| A · Entrada e saída informadas | Ao selecionar 10/01/2027 na entrada, a saída também exibiu 10/01/2027. Após selecionar 13/01/2027 na saída, a ficha mostrou 3 diárias. | Reler as duas datas e o cálculo antes de salvar. |
| B · Saída ausente | Em um novo formulário, a saída continuou em 10/01/2027 mesmo sem essa informação na confirmação. O campo de diárias ficou vazio. | Pedir a data de saída à agência. A mensagem automática da ferramenta ainda precisa ser implementada e testada. |

Nos dois ensaios, **Voltar** abriu a confirmação de descarte. O painel de Vendas voltou a aparecer. A busca pelo nome inteiro do hotel chegou a expirar. A busca pelo prefixo permitiu selecionar o nome completo correto. [Comportamento do formulário](../../paxpro/vendas/hospedagem.md#campos-e-comportamento-observado)

## Teste de gravação e reabertura

Em **07/12/2026**, a autorização cobriu a gravação de uma única venda fictícia na conta da agência. O teste usou o viajante **Teste Hospedagem** e o localizador `TESTE-HOSP-0712-2304`. Usou as datas e os cadastros do caso A. A leitura do documento foi simulada e o Playwright operou a interface.

| Ponto de verificação | Resultado observado |
| --- | --- |
| Antes de gravar | A busca pelo localizador retornou zero cartões. |
| Salvar e confirmar | O PaxPro avisou que salvar resultaria no fechamento da venda. Após **Ok**, exibiu “Venda salva com sucesso.” e atribuiu o número **127**. |
| Buscar pelo localizador | A consulta encontrou um único cartão, **Venda 127**. |
| Buscar pelo número | A busca por **No. Venda** também encontrou o cartão. A ficha reabriu por **Editar**. |
| Conferir a hospedagem | Os 12 campos conferiram com o preenchimento. Total bruto e líquido em **0,00**. |
| Conferir o comprador | A ficha reabriu com **Teste Hospedagem** em **Responsável pela compra**. O teste havia informado somente o viajante. |

Em **08/12/2026**, a venda 127 foi consultada para ilustrar o procedimento com recortes da interface. Naquele momento, faltava conferir uma venda com tarifa e definir como agir quando a confirmação omite o comprador. O cancelamento é uma operação separada.

## Quatro testes independentes com valores · 08/12/2026

Cada agente recebeu uma confirmação fictícia diferente, a autorização para gravar e uma sessão autenticada de Playwright na conta Gil Travel Agency. Os quatro casos continham uma hospedagem, um viajante identificado também como comprador e uma tarifa em reais para a estadia inteira, com taxas e desconto iguais a zero. O único procedimento fornecido foi o SOP da revisão `1757cd6`. [SOP de criação](../criar-venda-hospedagem.sop.md)

| Venda | Título gravado | Localizador fictício | Entrada e saída em 2027 | Diárias | Total bruto e líquido |
| --- | --- | --- | --- | ---: | ---: |
| 128 | TESTE AZALEIA | `TST-0812-A3E500` | 15 a 17 de fevereiro | 2 | R$ 840,00 |
| 129 | TESTE BROMELIA | `TST-0812-B3E500` | 3 a 6 de março | 3 | R$ 1.275,00 |
| 130 | TESTE CAMELIA | `TST-0812-C3E500` | 21 a 22 de abril | 1 | R$ 369,90 |
| 131 | TESTE DALIA | `TST-0812-D3E500` | 5 a 9 de maio | 4 | R$ 1.560,00 |

Antes de abrir **Nova venda**, cada agente buscou apenas pelo seu localizador e encontrou zero cartões. Cada agente clicou uma vez em **Salvar venda**, buscou o número atribuído e reabriu a ficha por **Editar**. A conferência cobriu operadora, hotel, emissão, localizador, entrada, saída, diárias, acomodação, categoria, regime, nome e sobrenome. Nos quatro casos, os 12 campos conferiram. O título, o comprador e os valores também foram verificados. Uma segunda consulta por localizador retornou exatamente um cartão por reserva, com o número esperado.

### O que a execução revelou sobre o SOP

| Momento | O que ocorreu | Implicação para a demonstração |
| --- | --- | --- |
| Identificar o teste e preencher a tarifa | Os agentes encontraram o título no cabeçalho da venda e a tarifa na seção **Viajante → Recebimento → Tarifa (BRL)**. | Incluir os dois caminhos no SOP. Especificar se o valor da confirmação é da estadia inteira e conferir o total antes e depois de salvar. |
| Identificar quem comprou | O comprador já vinha identificado em cada confirmação. Na venda 129, o campo estava vazio e a busca por sobrenome não encontrou cadastro. O agente pediu uma decisão. O operador autorizou deixar o campo vazio e conferir depois. Nas vendas 128 e 130, os agentes consultaram a ajuda do campo, que indica a seleção do primeiro viajante do primeiro item. | Registrar a condição observada de um viajante que também é o comprador. A situação em que outra pessoa paga continua em aberto. |
| Conferir a saída | Na venda 130, a saída digitada voltou à data de entrada. Selecionar a saída no calendário produziu a diária correta. | Reler a entrada, a saída e a quantidade de diárias após a seleção. |
| Reconhecer a gravação | No teste anterior da venda 127, o sistema pediu confirmação de fechamento. Neste lote, as quatro vendas receberam um número com um único clique em **Salvar venda**. Nas vendas 129 e 130 apareceu um **OK** transitório. | Distinguir um pedido de confirmação de uma mensagem de sucesso. Se a resposta desaparecer, consultar a venda antes de qualquer nova tentativa. |

Dois agentes também pediram confirmação do escopo por terem recebido uma instrução anterior de configuração. A resposta apenas reiterou a autorização do lote, sem orientar a navegação. A única intervenção sobre o preenchimento foi a decisão sobre o comprador na venda 129.

As quatro vendas fictícias somam **R$ 4.044,90** e permanecem registradas na conta. O teste não incluiu cobrança, recebimento ou pagamento. A rodada cobriu criação e conferência com dados completos. Extração de uma confirmação real, comprador diferente do viajante, aviso de reserva já cadastrada e cancelamento continuam fora da evidência desta rodada.
