# Demonstração de lançamento de hospedagem no PaxPro

## Escopo da demonstração · 08/12/2026

**Rotina comercial:** lançamento de vendas no PaxPro. A demonstração usa hospedagem como exemplo. Os tipos de produto cobertos pelo piloto pago ainda dependem de acordo com a agência. [Condições comerciais apresentadas](#condições-comerciais-apresentadas)

| Fluxo | Critério de aceite da demonstração | Evidência e verificação pendente |
| --- | --- | --- |
| **DEMO-01 · Criar a venda com uma hospedagem** | A pessoa cola uma confirmação fictícia, confere os dados extraídos e aprova. Para uma reserva nova, a ferramenta grava a venda uma vez, reabre a ficha e mostra o número atribuído. | Agentes usando o SOP e Playwright criaram e reabriram as vendas 128 a 131. Os 12 campos de hospedagem e viajante e o valor coincidiram em cada ficha. Falta testar a sequência completa no aplicativo, desde a leitura do texto por IA até a aprovação e a conferência final. [Registro dos quatro testes](../playbooks/fluxos/criar-venda-hospedagem.md) · [ADR da extração](../adr/0001-extrair-confirmacao-com-ia.md) |
| **DEMO-02 · Cancelar a mesma venda de teste** | Para uma hospedagem com um viajante e sem títulos financeiros, a busca pelo número volta a mostrar o mesmo cartão com **CANCELADA** após a gravação. | Na venda 127, criada anteriormente para o teste, esse resultado foi observado em 08/12/2026. Ela tinha valor zero. O caminho com títulos permanece em revisão. [Registro da execução](../playbooks/fluxos/cancelar-venda-de-teste.md) · [Procedimento de cancelamento](../playbooks/cancelar-venda-de-teste.md) |

**Busca inicial da demonstração.** Gil cola a confirmação. A ferramenta prepara a busca na conta da agência, remove eventuais filtros restritivos e consulta uma única vez pelo localizador. Se a consulta terminar com zero vendas, abre o rascunho de uma nova hospedagem. Se a consulta falhar, mantém o lançamento em pausa. Depois de salvar, busca pelo número atribuído para conferir a gravação. A demonstração de cancelamento usa essa mesma venda de teste.

**Aceite quando a hospedagem já existe.** Ao receber a mesma confirmação, a ferramenta identifica a reserva pelo localizador, hotel, datas e viajante. O aviso de duplicidade identifica a estadia pelo nome do hóspede, pelo hotel e pelas datas. Informa que a hospedagem já está cadastrada e apresenta o número da venda no fim, para consulta. A operação termina com a venda original.

**Aceite quando há dúvida.** A pessoa consegue decidir pela descrição da hospedagem, mesmo sem conhecer o número da venda. Quando uma data diverge, vê a data do e-mail e a do PaxPro e pode indicar que é a mesma hospedagem, que é outra ou que vai conferir depois. Para várias opções, vê o que as distingue e pode indicar que nenhuma corresponde. Adiar mantém o lançamento pendente. Identificar a reserva preserva a venda existente. A busca foi observada no teste da venda 127. As mensagens e decisões na interface da ferramenta ainda precisam ser implementadas e testadas.

A planilha mensal fica fora da demonstração. A extração da confirmação por IA segue por implementar. Os itens abaixo preservam a proposta anterior, discutida para uma venda já existente.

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
