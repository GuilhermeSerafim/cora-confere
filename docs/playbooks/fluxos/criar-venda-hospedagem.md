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

Em **08/12/2026**, a venda 127 foi consultada para ilustrar o procedimento com recortes da interface. Seguem em aberto a regra automática para comprador ausente e as exigências de uma venda com valores financeiros. O cancelamento é uma operação separada.
