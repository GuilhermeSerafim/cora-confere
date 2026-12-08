# Demonstração de lançamento de hospedagem no PaxPro

## Escopo da demonstração · 08/12/2026

**Rotina comercial:** lançamento de vendas no PaxPro. A demonstração usa hospedagem como exemplo. Os tipos de produto cobertos pelo piloto pago ainda dependem de acordo com a agência. [Condições comerciais apresentadas](#condições-comerciais-apresentadas)

**Entrega da demonstração.** A pessoa que vai apresentar o produto instala e abre o aplicativo no seu próprio PC Windows. Ela conduz a criação e o cancelamento pela interface do aplicativo. O aplicativo executa os passos no PaxPro e devolve o resultado na tela. A execução deve funcionar sem condução pelo chat do Codex.

| Fluxo | Teste do playbook na interface do PaxPro | Aceite pelo aplicativo instalado |
| --- | --- | --- |
| **DEMO-01 · Criar a venda com uma hospedagem** | Os agentes criaram e reabriram as vendas 128 a 131 usando o SOP e Playwright. Os 12 campos e o valor conferiram em cada ficha. [Registro dos testes](#testes-de-demo-01) | **Pendente.** A pessoa cola uma confirmação fictícia de uma reserva nova, confere os dados extraídos por IA e aprova. O aplicativo grava uma única venda, reabre a ficha e mostra o número atribuído. [ADR da extração](../adr/0001-extrair-confirmacao-com-ia.md) |
| **DEMO-02 · Cancelar a mesma venda de teste** | A busca pelo número da venda 127 retornou o cartão com **CANCELADA**. O cenário tinha uma hospedagem, um viajante e nenhum título financeiro. [Registro do teste](#teste-de-demo-02) | **Pendente.** Pelo aplicativo, a pessoa solicita o cancelamento da venda criada em DEMO-01. O aplicativo verifica os dois financeiros, executa o cancelamento no cenário sem títulos e exibe o resultado após reencontrar o mesmo número com o status **CANCELADA**. [Playbook](../playbooks/cancelar-venda-de-teste/cancelar-venda-de-teste.md) |

**Busca inicial da demonstração.** Gil cola a confirmação. A ferramenta prepara a busca na conta da agência, remove eventuais filtros restritivos e consulta uma única vez pelo localizador. Se a consulta terminar com zero vendas, abre o rascunho de uma nova hospedagem. Se a consulta falhar, mantém o lançamento em pausa. Depois de salvar, busca pelo número atribuído para conferir a gravação. A demonstração de cancelamento usa essa mesma venda de teste.

**Aceite quando a hospedagem já existe.** Ao receber a mesma confirmação, a ferramenta identifica a reserva pelo localizador, hotel, datas e viajante. O aviso de duplicidade identifica a estadia pelo nome do hóspede, pelo hotel e pelas datas. Informa que a hospedagem já está cadastrada e apresenta o número da venda no fim, para consulta. A operação termina com a venda original.

**Aceite quando há dúvida.** A pessoa consegue decidir pela descrição da hospedagem, mesmo sem conhecer o número da venda. Quando uma data diverge, vê a data do e-mail e a do PaxPro e pode indicar que é a mesma hospedagem, que é outra ou que vai conferir depois. Para várias opções, vê o que as distingue e pode indicar que nenhuma corresponde. Adiar mantém o lançamento pendente. Identificar a reserva preserva a venda existente. A busca foi observada no teste da venda 127. As mensagens e decisões na interface da ferramenta ainda precisam ser implementadas e testadas.

A planilha mensal fica fora da demonstração. A extração da confirmação por IA segue por implementar. A proposta apresentada na reunião para uma venda já existente está registrada após as evidências.

## Evidência do produto instalado

**Teste de ponta a ponta no PC de apresentação: pendente.** Para verificar a demonstração, instalar e abrir uma versão identificável do aplicativo, executar DEMO-01 e, na mesma execução, usar o número gerado em DEMO-02. Ao concluir, registrar a versão instalada, a data e o número da venda fictícia. Anexar uma captura ou gravação que permita conferir o resultado exibido pelo aplicativo e o estado correspondente no PaxPro. Se só a criação funcionar, registrar esse resultado em DEMO-01 e manter DEMO-02 pendente.

O aceite da Gil é uma verificação posterior: ao assistir à demonstração, ela avalia se o fluxo resolve a rotina da agência.

## Evidências de teste dos playbooks no PaxPro

### Testes de DEMO-01

| Data e cenário | Resultado observado |
| --- | --- |
| 07/12/2026 · Dois rascunhos com a reserva fictícia `DEMO-HOSP-0712` | Ao selecionar 10/01/2027 como entrada, o PaxPro repetiu a data na saída. Com a saída confirmada em 13/01, calculou três diárias. Sem saída na confirmação, a tela manteve 10/01 e deixou as diárias em branco. Ambos os rascunhos foram descartados. Na busca de hotel, o nome completo chegou a expirar e a busca por prefixo permitiu selecionar o cadastro correto. |
| 07/12/2026 · Venda fictícia 127, sem tarifa | A busca inicial pelo localizador `TESTE-HOSP-0712-2304` retornou zero cartões. O PaxPro pediu confirmação de fechamento ao salvar. Depois, tanto a busca pelo localizador quanto pelo número encontrou a venda 127. Na ficha reaberta, os 12 campos conferiram, os totais estavam zerados e o primeiro viajante apareceu como comprador. [Captura da reserva reaberta](../playbooks/criar-venda-hospedagem/imagens/reserva-reaberta.png) |

Em 08/12/2026, quatro agentes receberam confirmações fictícias diferentes e usaram o mesmo SOP da revisão `1757cd6`, cada um em sua sessão de Playwright. Cada reserva tinha uma hospedagem, um viajante identificado como comprador e uma tarifa para a estadia inteira, sem taxas nem desconto. A busca inicial retornou zero cartões em cada caso. Depois de um clique em **Salvar venda**, os agentes reabriram as fichas e conferiram fornecedor, hotel, emissão, localizador, entrada, saída, diárias, acomodação, categoria, regime, nome e sobrenome. Também conferiram título, comprador e valores. Uma busca independente por cada localizador retornou exatamente um cartão com o número esperado.

| Venda | Título do teste | Localizador | Estadia em 2027 | Diárias | Total bruto e líquido |
| --- | --- | --- | --- | ---: | ---: |
| 128 | TESTE AZALEIA | `TST-0812-A3E500` | 15 a 17 de fevereiro | 2 | R$ 840,00 |
| 129 | TESTE BROMELIA | `TST-0812-B3E500` | 3 a 6 de março | 3 | R$ 1.275,00 |
| 130 | TESTE CAMELIA | `TST-0812-C3E500` | 21 a 22 de abril | 1 | R$ 369,90 |
| 131 | TESTE DALIA | `TST-0812-D3E500` | 5 a 9 de maio | 4 | R$ 1.560,00 |

Os quatro registros somaram **R$ 4.044,90** em valores fictícios. A rodada terminou sem cobrança, recebimento ou pagamento. [Procedimento de criação](../playbooks/criar-venda-hospedagem/criar-venda-hospedagem.md) · [SOP usado nos quatro testes, revisão 1757cd6](https://github.com/GuilhermeSerafim/gil-agencia-viagens/blob/1757cd6ada12331e558e1e2a00aa0f492c9875d6/docs/playbooks/criar-venda-hospedagem.sop.md)

- **Título e tarifa.** Os agentes localizaram o título no cabeçalho e a tarifa em **Viajante → Recebimento → Tarifa (BRL)**.
- **Comprador.** Nas vendas 128 e 130, a ajuda do campo explicou que o primeiro viajante do primeiro item seria selecionado se o campo ficasse vazio. Na venda 129, a busca por sobrenome não encontrou cadastro. O operador autorizou deixar o campo vazio e o comprador esperado apareceu na reabertura. Essa foi a única intervenção sobre o preenchimento. Dois agentes também reconfirmaram a autorização para o teste.
- **Datas e gravação.** Na venda 130, digitar a saída repôs a data de entrada. Selecioná-la no calendário produziu a diária correta. Nas vendas 129 e 130 apareceu um **OK** transitório. Todos os números foram atribuídos após um único clique em **Salvar venda**.

**Ainda por verificar no produto:** extração de uma confirmação real, revisão e aprovação na tela da ferramenta, aviso de dado ausente ou reserva já cadastrada e tratamento de comprador diferente do viajante. A aceitação da rotina pela agência continua pendente.

### Teste de DEMO-02

Em 08/12/2026, a busca por número identificou a venda **127 — TESTE HOSPEDAGEM**, com uma hospedagem, um viajante, localizador `TESTE-HOSP-0712-2304` e valor de R$ 0,00. A transcrição foi comparada com a execução na conta da agência. [Aula de cancelamento](../context/cancelamento-de-vendas.txt) · [Procedimento de cancelamento](../playbooks/cancelar-venda-de-teste/cancelar-venda-de-teste.md)

| Trecho da aula | Resultado na venda 127 |
| --- | --- |
| 00:17–00:45 · Conferência financeira | **Financeiro Cliente** no cartão abriu o sumário sem linhas e com **Total de títulos 0,00**. O atalho no rodapé da ficha e a troca para **Pagamento Fornecedor Agência** pediram para salvar e fechar. O primeiro aviso foi dispensado. A troca para o fornecedor foi confirmada e gravou a venda antes das remoções. O resumo do fornecedor mostrou **Títulos 0,00** e nenhuma linha para a reserva. |
| 00:58–01:25 · Viajante, produto e gravação | Após remover o viajante, o nome continuou visível com **Contato desabilitado, reabilitar?**. Ao cancelar o produto, o comando mudou para **Reabrir**. O salvamento final pediu confirmação de fechamento e exibiu **Venda salva com sucesso.** |
| 00:03–00:15 e 01:26–01:32 · Histórico | Uma nova busca por número retornou um único cartão cinza, com o mesmo número, título e status **CANCELADA**. [Captura do cartão após o teste](../playbooks/cancelar-venda-de-teste/imagens/venda-cancelada.png) |

**Limite do teste.** A aula menciona **Pago** e a lixeira dos títulos. A transcrição entre 00:34 e 00:39 é ambígua sobre a baixa. Como a venda 127 não tinha títulos, seguem em aberto a ordem da baixa e da exclusão, o efeito nas parcelas e os casos com vários produtos ou viajantes. O cancelamento verificado foi o do registro no PaxPro. Pedidos ao hotel e devoluções de dinheiro são operações separadas.

## Proposta apresentada na reunião · revisão de 07/12/2026

Gil quer reduzir o trabalho de copiar dados de vendas que chegam por e-mail. A pergunta da demo é se ela consegue usar uma confirmação de hospedagem para preencher uma venda existente no PaxPro e conferir os dados antes de salvar. O prazo combinado na reunião para o envio da demonstração gratuita foi domingo, 06/12. A contratação depende da avaliação de Gil. [Call de descoberta, 02:49–04:25, 13:57–15:34 e 17:41–19:35](../context/perguntas-e-resultados.md#o-que-já-sabemos)

### Fluxo proposto para uma venda existente

| Regra | Comportamento esperado | Origem |
| --- | --- | --- |
| H01 · Ler a confirmação | Gil cola o texto da confirmação e informa o número da venda. A ferramenta identifica hotel, entrada, saída e código da reserva e indica os dados ausentes. O código do fornecedor e o número da venda no PaxPro são campos distintos. | Fluxo aceito para demonstração na call, 13:57–15:17. |
| H02 · Localizar e preencher | A ferramenta localiza a venda indicada, confere o número e preenche os campos de hospedagem mapeados. Se não conseguir identificar uma única venda, interrompe o preenchimento. | Localização e preenchimento descritos na call, 14:22–14:30. A interrupção é uma regra proposta no contexto anterior à reunião (arquivo local `docs/context/gil-travel-paxpro.md`). |
| H03 · Conferir e salvar | Gil confere o preenchimento antes de salvar. Se o valor recebido divergir do que já está na venda, vê os dois e escolhe qual manter. Uma informação ausente na confirmação preserva o valor já cadastrado. | Revisão inicial discutida na call, 17:11–17:30. O tratamento de divergências e ausências é uma proposta para validar com Gil. |

A demo começa com texto colado e cobre uma hospedagem em uma venda de teste. Integração com Outlook, planilha financeira, agenda e check-in de passageiros ficam para outras etapas. O modo autônomo foi discutido para o piloto pago. As condições em que Gil autoriza salvar automaticamente ainda precisam ser combinadas. [Call, 08:23–08:50, 14:39–15:17, 17:41–18:13 e 19:21–19:35](../context/perguntas-e-resultados.md#o-que-já-sabemos)

A decisão de usar IA para extrair os campos de H01 está registrada no [ADR 0001](../adr/0001-extrair-confirmacao-com-ia.md). A implementação está pendente.

### Condições comerciais apresentadas

**Condição apresentada na reunião.** Gil vê a demonstração gratuitamente e decide depois se quer contratar a rotina. A proposta foi de R$ 2.500 por rotina, com R$ 1.250 na contratação e R$ 1.250 na entrega. O valor total inclui o modo com aprovação e o modo autônomo. Gil achou o preço justo e pediu para ver o projeto. A contratação continua em aberto. [Reunião, 14:52–15:34 e 16:44–19:14](../context/perguntas-e-resultados.md#o-que-já-sabemos)

| Etapa | Entrega proposta | Como reconhecer o fim da etapa |
| --- | --- | --- |
| Demonstração gratuita | Usar uma venda de teste na conta da agência. Colar uma confirmação fictícia, informar o número da venda e mostrar os quatro campos preenchidos no item de hospedagem. Repetir o exemplo sem o código da reserva. | Gil vê o resultado no PaxPro e pode dizer se isso resolve o trabalho que faz hoje e o que precisaria mudar. Se preferir encerrar aqui, o valor devido é R$ 0. |
| Implementação paga | Após a aprovação do escopo e a contratação por Gil, configurar a rotina para uso pela agência com o formato de confirmação acordado. A entrega contempla o modo com aprovação e o modo autônomo nas condições combinadas com Gil. | Critério de aceite proposto: Gil consegue, por conta própria, concluir um lançamento com uma confirmação representativa. Em testes combinados, um caso completo autorizado é salvo automaticamente e uma divergência volta para revisão. Conferir a venda reaberta para verificar o que ficou gravado. |

**Decisão a tomar na demo.** Confirmar se a venda normalmente já existe quando chega a confirmação. Se o trabalho real começar em **Nova venda**, redefinir a rotina e seus critérios de entrega antes de confirmar a contratação. Combinar também quais casos podem ser salvos automaticamente. Os exemplos e critérios acima ainda dependem de acordo com Gil.

### Cenários da proposta anterior

Usar dados fictícios. O número de venda deve corresponder a uma venda de teste identificada para a demonstração.

| Cenário | Ação | Resultado observável |
| --- | --- | --- |
| Confirmação completa · H01–H03 | Colar “Reserva ABC123 confirmada no Hotel Aurora, de 10/01/2027 a 13/01/2027” e informar o número da venda de teste. | A venda indicada mostra Hotel Aurora, entrada em 10/01/2027, saída em 13/01/2027 e código ABC123. Gil pode conferir os quatro campos antes de salvar. |
| Código ausente · H01, H03 | Repetir com as mesmas datas e hotel, omitindo ABC123. | A ferramenta sinaliza que o código está ausente. Se a venda já tiver um código, ele permanece preenchido. |
| Datas divergentes · H03 | Usar uma venda de teste com entrada em 11/01/2027 e uma confirmação com entrada em 10/01/2027. | Gil vê qual data veio de cada fonte e escolhe qual manter antes de salvar. |
| Venda não localizada · H02 | Informar um número inexistente. | A ferramenta informa que não localizou a venda. Nenhuma outra venda recebe os dados. |

### Evidências e questões da proposta anterior

- **Observado em 04/12:** busca por número com e sem correspondência, abertura de um item de hospedagem existente, sugestão de hotel em formulário novo e cálculo de três diárias para 10–13/01/2027. Os campos e o comportamento do calendário estão no [guia de hospedagem do PaxPro](../paxpro/vendas/hospedagem.md).
- **Antes da demo:** implementar o fluxo, identificar uma venda de teste e executar os cenários acima. A inspeção da interface cobre etapas isoladas. Os quatro cenários do produto completo continuam pendentes.
- **Premissa da demo:** os cenários H01–H03 partem de uma venda existente. O software também permite criar a venda do zero. A sequência habitual entre receber o e-mail e criar a venda continua desconhecida e pode ser avaliada na demonstração. O mapeamento para os testes inclui a criação do zero e o cancelamento. A revisão desses fluxos segue o [procedimento dos playbooks](../playbooks/README.md). A gravação e a reabertura de uma venda criada pela ferramenta ainda precisam de verificação.
- **Com Gil:** testar uma confirmação representativa do fornecedor e confirmar como ela trata campos ausentes e divergências. Se ela quiser avançar, registrar sua aprovação, os ajustes solicitados e os critérios de entrega do piloto pago. O ganho de tempo depende de medir a rotina com ela.
