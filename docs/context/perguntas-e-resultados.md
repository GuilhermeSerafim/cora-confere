# Lançamento de vendas — perguntas e resultados

**Situação em 07/12/2026.** Gil relatou dificuldade para deixar os dados das vendas em dia para a reunião com Denise. A demonstração cobre uma parte desse trabalho: preencher os dados de hospedagem a partir de uma confirmação. Falta entender qual tarefa essa etapa elimina para a agência. A economia de tempo e de dinheiro ainda precisa ser medida. [Escopo da demonstração](../specs/hospedagem-paxpro.md)

## O que já sabemos

| Assunto | Evidência | O que falta saber |
| --- | --- | --- |
| Quem lança e quem usa os dados | Gil descreveu como ela mesma busca os e-mails e preenche a planilha, linha por linha. Denise é a educadora financeira que se reúne com ela uma vez por mês para conferir o financeiro. Na ocasião, Gil relatou cerca de três meses de atraso. (Call, 03:01–05:53) | Quem lança as vendas no PaxPro hoje? Há uma vendedora ou outra pessoa remunerada para isso? |
| Seis horas | Ao falar da **planilha**, Gil estimou umas seis horas quando reserva um dia inteiro. Disse também que o trabalho mensal às vezes ocupa três dias. As horas desses três dias ficaram sem quantificação. (Call, 07:44–08:11) | Quanto desse esforço é localizar e interpretar e-mails, quanto é digitar e quanto é conferir? Qual parcela o piloto de hospedagem alcança? |
| Onde a venda já existe | Gil deu o exemplo de uma passagem já vendida cujo bilhete chegou por e-mail. Na demo proposta por Guilherme, a pessoa informa um número de venda existente no PaxPro. (Call, 09:59–10:26 e 13:57–14:38) | Quando chega uma confirmação de hotel, já existe a venda no PaxPro? Quem a criou? Já existe também o item de hospedagem? |
| Histórico do PaxPro | A consulta de 04/12 encontrou **6 vendas** com data de criação entre dezembro/2025 e novembro/2026, considerando todos os produtos. Uma venda pode reunir vários itens. [Contagem e método](../paxpro/vendas/busca.md#como-ler-o-histórico) | Quantas vendas foram efetivamente feitas no mesmo período? Quantas confirmações de hospedagem poderiam passar pelo piloto? |
| Resultado desejado | Gil quer que a venda recebida por e-mail alimente o financeiro e ajude a acompanhar a viagem. Denise usa a planilha para apurar o que a agência gerou no mês e recomendou o PaxPro. A planilha ficou fora da primeira etapa. (Call, 04:49–05:12, 05:39–06:07, 09:59–10:26 e 19:21–19:35) | Quais dados a Denise precisa receber? Depois de preencher os quatro campos de hospedagem, o que ainda precisa ser lançado ou conferido para a venda entrar no fechamento? |

Os **10 minutos por venda, 10 segundos com a ferramenta e cinco horas economizadas** foram um exemplo hipotético apresentado por Guilherme. A call não contém uma medição de antes e depois. (Call, 16:08–16:29)

**Demonstração e contratação.** Guilherme propôs colar a confirmação, informar o número da venda e revisar os dados preenchidos. Gil aceitou ver a demonstração gratuita. O preço apresentado para uma rotina foi de R$ 2.500, metade na contratação e metade na entrega, com aprovação humana e possibilidade de automação posterior. Gil pediu para ver o projeto. A contratação e os ganhos operacionais continuam em aberto. (Call, 13:57–15:17 e 16:44–19:35)

## Três perguntas para a demonstração

1. **“Gil, pega a última hospedagem que você vendeu. Quando chegou a confirmação, o que já estava no PaxPro? Quem fez o restante até a Denise poder usar essa venda?”** Se outra pessoa lançou os dados, perguntar como esse trabalho é pago e se a despesa mudaria com a automação.
2. **“Imagina que hotel, entrada, saída e reserva já vieram preenchidos e conferidos. O que você ou a Denise deixariam de fazer? O que ainda teriam que passar para a planilha?”** Usar a última hospedagem para identificar o trabalho que realmente desaparece.
3. **“No próximo fechamento, o que você gostaria de conseguir fazer que hoje fica atrasado ou dá trabalho? Como você perceberia que valeu a pena?”** Registrar a resposta nas palavras dela. A partir daí, combinar o que medir e qual resultado seria suficiente para contratar.

## Como medir o resultado escolhido com Gil

| Se o que importa for… | Antes do piloto | Na comparação com o piloto |
| --- | --- | --- |
| Liberar tempo | Num mês identificado, contar as confirmações de hospedagem que cabem no escopo. Cronometrar casos representativos desde a abertura da confirmação até o registro conferido. Anotar quem faz cada etapa e incluir um caso que exija correção. | Repetir com casos comparáveis até o mesmo ponto. Incluir o tempo de colar o texto, localizar a venda, revisar, corrigir e concluir manualmente os casos que a ferramenta devolve. |
| Chegar ao fechamento com as vendas em dia | Para o último fechamento, contar quantas hospedagens deveriam estar prontas e quantas a Denise conseguiu usar sem pedir complementos. Usar uma lista de confirmações como referência para incluir as que ficaram fora do sistema. | No fechamento seguinte, comparar a proporção pronta até a reunião. Registrar que informação ainda faltou e se alguém precisou digitar os mesmos dados na planilha. |
| Reduzir um desembolso | Se houver pagamento por lançamento, registrar como é cobrado e quanto foi pago pelos casos elegíveis no período. | Conferir quanto deixou efetivamente de ser pago e quais custos o piloto acrescentou. Se o pagamento continuar igual, o ganho a avaliar é o uso do tempo liberado. |

Para estimar **horas liberadas por mês**, multiplicar os casos elegíveis por mês pela diferença média de minutos de trabalho humano por caso e dividir por 60. Se hoje algumas vendas ficam sem lançamento, registrar essas vendas à parte como **trabalho que passou a ser concluído**. Assim conseguimos mostrar tanto o tempo recuperado quanto a melhora na cobertura.

| Resultado escolhido por Gil | Período e valor antes | Meta combinada | Período e valor depois | Evidência |
| --- | --- | --- | --- | --- |
| A definir na demonstração | A medir | A combinar | A medir no piloto | Exemplo da venda ou contagem usada na comparação |
