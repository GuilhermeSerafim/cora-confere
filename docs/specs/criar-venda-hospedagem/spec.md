# DEMO-01 · Criar uma venda de hospedagem

Quem opera o aplicativo cola a confirmação fictícia de uma hospedagem com um viajante. A ferramenta extrai os dados, identifica a reserva pelo localizador do fornecedor e permite revisar o lançamento. Uma venda nova só está confirmada quando a ficha salva reabre no PaxPro e confere com os dados aprovados. A escolha de ler o texto com IA está registrada no [ADR 0001](../../adr/0001-extrair-confirmacao-com-ia.md).

## Cenários de aceite

| Condição inicial | Ação | Resultado esperado |
| --- | --- | --- |
| O documento cobre dois hóspedes, mais de uma hospedagem ou outro produto | Colar a confirmação. | A ferramenta identifica o que excede o caso da demo e encerra antes de oferecer uma gravação parcial. Uma pessoa identificada apenas como compradora pode acompanhar o nome do único hóspede. |
| Confirmação completa de reserva nova | Colar a confirmação. A ferramenta consulta uma vez pelo localizador como único critério, removendo filtros restritivos como o período. | Com a busca concluída e zero vendas encontradas, abre o rascunho. A pessoa vê os dados extraídos para revisão. |
| Dados da reserva conferidos | Aprovar o lançamento. | A ferramenta grava uma única venda, busca o número atribuído pelo PaxPro, reabre a ficha, confere os campos aprovados e mostra o número da venda. |
| Falta a data de saída | Colar a confirmação incompleta. | A ferramenta sinaliza o dado ausente e aguarda a data. Uma saída preenchida automaticamente pelo PaxPro não supre a informação que falta na confirmação. |
| O documento identifica a hóspede Ana e Paulo como responsável pela compra | Colar a confirmação. | O resumo mostra Ana como hóspede e Paulo como comprador e pede a aprovação do lançamento. Dois nomes em uma lista de hóspedes, por si só, não identificam o comprador. |
| O documento identifica apenas a hóspede Ana | Revisar o resumo. | A pergunta abaixo do resumo explicita o efeito de salvar e pede confirmação para registrar Ana como responsável pela compra. “Pode” aprova o lançamento com Ana nos dois papéis. Se a pessoa indicar Paulo, a ferramenta preserva Ana como hóspede, confere a identificação de Paulo no PaxPro, apresenta o resumo corrigido e aguarda nova aprovação. Um comprador indicado que não possa ser identificado mantém a venda pendente. |
| A mesma hospedagem já existe | Colar novamente a confirmação. | A ferramenta compara localizador, hotel, datas e viajante, informa que a hospedagem já está cadastrada e encerra a criação. O aviso identifica hóspede, hotel e estadia, com o número da venda no fim para consulta. |
| Há uma divergência ou várias candidatas | Conferir os dados do e-mail e os do PaxPro. | A pessoa vê o que difere (por exemplo, as duas datas de saída) e escolhe **É a mesma hospedagem**, **É outra hospedagem** ou **Vou conferir depois**. Para várias opções, vê os dados de cada uma e pode indicar **Nenhuma dessas**. Ao indicar outra hospedagem, a ferramenta descarta a candidata e verifica as demais. Adiar mantém o lançamento pendente. Identificar a reserva preserva a venda existente. |
| A busca falha ou o retorno ao salvar é incerto | Tentar localizar a reserva. | A criação fica em pausa se a busca inicial falhar. Se já houve tentativa de gravação, a ferramenta consulta o registro antes de qualquer nova tentativa. |

**Aceite no aplicativo instalado: pendente.** O teste de criação começa com uma confirmação nova na interface do aplicativo e termina com o número e os dados conferidos no PaxPro. [Roteiro no Windows](../demonstracao-windows/aceite.md)

A regra de confirmação do comprador foi aprovada para o produto em 08/12/2026. O SOP usado nos ensaios ainda descreve essa pergunta como proposta. A implementação segue a regra acima. O caso de um comprador diferente do hóspede precisa ser verificado na ficha reaberta. [Design do aplicativo](../demonstracao-windows/spec.md)

## Testes de DEMO-01

| Data e cenário | Resultado observado |
| --- | --- |
| 07/12/2026 · Dois rascunhos com a reserva fictícia `DEMO-HOSP-0712` | Ao selecionar 10/01/2027 como entrada, o PaxPro repetiu a data na saída. Com a saída confirmada em 13/01, calculou três diárias. Sem saída na confirmação, a tela manteve 10/01 e deixou as diárias em branco. Ambos os rascunhos foram descartados. Na busca de hotel, o nome completo chegou a expirar e a busca por prefixo permitiu selecionar o cadastro correto. |
| 07/12/2026 · Venda fictícia 127, sem tarifa | A busca inicial pelo localizador `TESTE-HOSP-0712-2304` retornou zero cartões. O PaxPro pediu confirmação de fechamento ao salvar. Depois, tanto a busca pelo localizador quanto pelo número encontrou a venda 127. Na ficha reaberta, os 12 campos conferiram, os totais estavam zerados e o primeiro viajante apareceu como comprador. [Captura da reserva reaberta](../../playbooks/criar-venda-hospedagem/imagens/reserva-reaberta.png) |

Em 08/12/2026, quatro agentes receberam confirmações fictícias diferentes e usaram o mesmo SOP da revisão `1757cd6`, cada um em sua sessão de Playwright. Cada reserva tinha uma hospedagem, um viajante identificado como comprador e uma tarifa para a estadia inteira, sem taxas nem desconto. A busca inicial retornou zero cartões em cada caso. Depois de um clique em **Salvar venda**, os agentes reabriram as fichas e conferiram fornecedor, hotel, emissão, localizador, entrada, saída, diárias, acomodação, categoria, regime, nome e sobrenome. Também conferiram título, comprador e valores. Uma busca independente por cada localizador retornou exatamente um cartão com o número esperado.

| Venda | Título do teste | Localizador | Estadia em 2027 | Diárias | Total bruto e líquido |
| --- | --- | --- | --- | ---: | ---: |
| 128 | TESTE AZALEIA | `TST-0812-A3E500` | 15 a 17 de fevereiro | 2 | R$ 840,00 |
| 129 | TESTE BROMELIA | `TST-0812-B3E500` | 3 a 6 de março | 3 | R$ 1.275,00 |
| 130 | TESTE CAMELIA | `TST-0812-C3E500` | 21 a 22 de abril | 1 | R$ 369,90 |
| 131 | TESTE DALIA | `TST-0812-D3E500` | 5 a 9 de maio | 4 | R$ 1.560,00 |

Os quatro registros somaram **R$ 4.044,90** em valores fictícios. A rodada terminou sem cobrança, recebimento ou pagamento. [Procedimento de criação](../../playbooks/criar-venda-hospedagem/criar-venda-hospedagem.md) · [SOP usado nos quatro testes, revisão 1757cd6](https://github.com/GuilhermeSerafim/gil-agencia-viagens/blob/1757cd6ada12331e558e1e2a00aa0f492c9875d6/docs/playbooks/criar-venda-hospedagem.sop.md)

- **Título e tarifa.** Os agentes localizaram o título no cabeçalho e a tarifa em **Viajante → Recebimento → Tarifa (BRL)**.
- **Comprador.** Nas vendas 128 e 130, a ajuda do campo explicou que o primeiro viajante do primeiro item seria selecionado se o campo ficasse vazio. Na venda 129, a busca por sobrenome não encontrou cadastro. O operador autorizou deixar o campo vazio e o comprador esperado apareceu na reabertura. Essa foi a única intervenção sobre o preenchimento. Dois agentes também reconfirmaram a autorização para o teste.
- **Datas e gravação.** Na venda 130, digitar a saída repôs a data de entrada. Selecioná-la no calendário produziu a diária correta. Nas vendas 129 e 130 apareceu um **OK** transitório. Todos os números foram atribuídos após um único clique em **Salvar venda**.

**Ainda por verificar no produto:** extração de uma confirmação real, revisão e aprovação na tela da ferramenta, aviso de dado ausente ou reserva já cadastrada e tratamento de comprador diferente do viajante. A aceitação da rotina pela agência continua pendente.
