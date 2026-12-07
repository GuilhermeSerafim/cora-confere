# Criar uma venda com uma hospedagem no PaxPro

**Em revisão.** Este fluxo começa quando Gil já vendeu a hospedagem, recebeu a confirmação e identificou que a venda ainda precisa ser cadastrada no PaxPro. Se a venda já existir, localizar o registro e decidir entre atualizar a hospedagem e acrescentar um item é outra operação. A sequência habitual da agência continua em aberto. [Perguntas para Gil](../../context/perguntas-e-resultados.md)

## O caminho a conferir

```mermaid
flowchart TD
  A["Gil indica que é uma nova venda e fornece a confirmação"] --> B["Ler os dados da compra, da hospedagem e do viajante"]
  B --> C["Abrir Vendas → nova venda → Diária de hospedagem"]
  C --> D["Preencher a ficha e procurar os cadastros correspondentes"]
  D --> E{"Falta um dado necessário, há divergência ou há mais de um cadastro plausível?"}
  E -->|Sim| F["Mostrar a pendência a Gil e conferir a informação"]
  F --> D
  E -->|Tudo resolvido| G["Gil revisa os dados e as diárias no PaxPro"]
```

Na conta da agência, o ensaio termina ao revisar a ficha e descartar o rascunho. Para confirmar a **criação de uma venda**, precisamos observar o segundo caminho em uma conta de testes. O cancelamento mantém o cartão no histórico. [Procedimento de revisão e limites do teste](../README.md)

```mermaid
flowchart TD
  R["Gil revisa os dados da hospedagem"] --> Q{"Onde ocorre o ensaio?"}
  Q -->|Conta da agência| V["Voltar e confirmar o descarte do rascunho"]
  Q -->|Conta de testes| S["Salvar venda e revisar o aviso de fechamento"]
  S --> T{"O resultado da gravação está identificado?"}
  T -->|Sim| B["Anotar o número, buscar a venda e reabrir para conferir os dados"]
  T -->|Erro ou resultado incerto| E["Ler a mensagem e conferir se houve registro antes de tentar de novo"]
```

## Confirmação usada no ensaio

> Confirmação de hospedagem · Reserva DEMO-HOSP-0712 · Emitida em 07/12/2026
>
> Operadora A confirma a estadia de Viajante Exemplo no Hotel A.
>
> Entrada em 10/01/2027 e saída em 13/01/2027. Acomodação Double, categoria Standard, com café da manhã.

**Operadora A** e **Hotel A** representam nomes completos escolhidos entre cadastros existentes para o exercício. A reserva e o viajante são fictícios. O exemplo B usa o mesmo texto e omite “e saída em 13/01/2027”. Não há horas, nome do comprador, preço de venda ou custo do fornecedor nesses exemplos.

## De onde vem cada informação

Em uma ferramenta implementada, a IA proporia os dados encontrados no e-mail. O ensaio de 07/12/2026 simulou essa leitura e preencheu a interface via Playwright. A tabela descreve o que conferir antes de considerar a ficha pronta.

| Campo no PaxPro | Origem ensaiada | Ação e decisão |
| --- | --- | --- |
| Data da venda e Consultor | Valores iniciais do PaxPro | A tela abriu com 07/12/2026 e consultor preenchido. Gil confere se correspondem à compra. **Emissão** tem campo e origem próprios. |
| Responsável pela compra e Viajante | O texto identifica o hóspede | Nome e sobrenome foram preenchidos na seção **Viajante** do item. O comprador ficou em branco. Cabe à agência identificar quem comprou quando esse dado for necessário. |
| Fornecedor e Hotel (Fornecedor de Serviço) | Dois nomes no texto, dois cadastros no PaxPro | Buscar cada nome no campo correspondente e conferir a opção selecionada. Se houver duas opções plausíveis, pedir que Gil identifique o cadastro correto. |
| Emissão, Reserva e Acomodação | Data de emissão, código e acomodação informados no texto | Preencher **Emissão** em 07/12/2026, **Reserva** com o código do fornecedor e **Acomodação** com Double. O número interno da venda continua pendente de gravação. |
| Categoria e Regime | Categoria e alimentação no texto | Selecionar **Standard** e **Café da Manhã** nas respectivas buscas. Ambos os campos foram anteriormente observados como obrigatórios no formulário. |
| Check-in, Check-out e Diária(s) | Datas do texto e cálculo do PaxPro | Selecionar as datas no calendário, reler os dois campos e conferir o cálculo. Horários ausentes ficaram em branco. |
| Serviços inclusos | Sem informação adicional | O campo opcional ficou vazio. O café da manhã já estava indicado em **Regime**. |
| Valores do cliente e do fornecedor | Sem valores na confirmação fictícia | A entrada financeira ficou fora deste ensaio. Falta saber de onde Gil obtém esses valores e quais deles Denise precisa para o fechamento. |

O [inventário de campos da tela](../../paxpro/vendas/nova-venda.md#campos-sinalizados-como-obrigatórios-no-formulário) registra os controles marcados como obrigatórios no navegador. As exigências do servidor no primeiro salvamento ainda precisam de verificação.

## Resultado observado em 07/12/2026

| Passo ou decisão | Resultado no rascunho | Revisão pendente |
| --- | --- | --- |
| Selecionar os cadastros | Nas duas fichas, a busca permitiu selecionar fornecedor, hotel, categoria e regime. Os quatro nomes continuaram correspondendo às opções escolhidas após o restante do preenchimento. | Validar com Gil o que ela faz quando o nome do e-mail é abreviado ou corresponde a mais de um cadastro. |
| **A · Entrada e saída informadas** | Os dois campos de data começaram vazios. Ao selecionar a entrada em **10/01**, a saída passou a **10/01**. Após selecionar **13/01** no check-out, a tela exibiu **3** diárias. A reserva, a acomodação e o nome do viajante permaneceram preenchidos. | Em um teste com gravação, conferir esses mesmos dados depois de reabrir a venda. |
| **B · Saída ausente no e-mail** | Em outro formulário vazio, foi selecionada apenas a entrada em **10/01**. Ao terminar a ficha, o check-out exibia **10/01/2027** e **Diária(s)** estava vazio. Isso ocorreu sem informar uma data de saída. | Regra proposta para a ferramenta: sinalizar **“Falta a data de saída na confirmação”** e aguardar a data conferida por Gil. O valor sugerido pelo PaxPro, sozinho, não comprova a saída. |
| Sair dos ensaios | Em ambos os casos, **Voltar** abriu a confirmação de descarte e devolveu ao painel de Vendas. Nenhuma venda ou contato de teste foi gravado. | A extração automática do texto, a mensagem de pendência, o salvamento e a reabertura continuam por testar. |

Uma tentativa de localizar o hotel pelo nome inteiro atingiu o tempo limite de espera. Ao repetir a busca pelo prefixo e conferir a correspondência completa na lista, a seleção funcionou. O fluxo proposto deve aguardar uma opção identificável antes de avançar. [Teste anterior das datas e da busca de hotel](../../paxpro/vendas/hospedagem.md#campos-e-comportamento-observado)

**Para a revisão com Guilherme:** confirmar o tratamento da data ausente e o ponto em que a ferramenta devolve a ficha à Gil. **Para a demonstração com Gil:** confirmar se ela realmente começa em **Nova venda** quando chega tal confirmação e o que ainda precisaria lançar para o financeiro. Aprovação do fluxo e publicação do playbook seguem pendentes. [Escopo da demo que parte de uma venda existente](../../specs/hospedagem-paxpro.md)
