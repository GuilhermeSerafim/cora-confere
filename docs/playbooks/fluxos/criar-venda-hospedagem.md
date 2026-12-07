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

Em 07/12/2026, Guilherme autorizou salvar uma única venda fictícia na conta da Gil para verificar a gravação e a reabertura. O registro permanece no histórico da agência. [Procedimento de revisão](../README.md)

```mermaid
flowchart TD
  R["Gil revisa os dados da hospedagem"] --> Q{"O ensaio inclui gravar a venda nesta conta?"}
  Q -->|Apenas preencher| V["Voltar e confirmar o descarte do rascunho"]
  Q -->|Gravação autorizada| S["Salvar venda e confirmar o aviso de fechamento"]
  S --> T{"O resultado da gravação está identificado?"}
  T -->|Sim| B["Anotar o número, buscar a venda e abrir Editar no cartão correspondente"]
  B --> C["Conferir hospedagem, viajante e quem aparece como responsável pela compra"]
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
| Responsável pela compra e Viajante | O texto identifica o hóspede | Preencher nome e sobrenome em **Viajante**. No teste gravado, ninguém informou o comprador e a ficha reabriu com o viajante também em **Responsável pela compra**. Quando quem comprou for relevante para o lançamento, conferir a identidade com o documento ou com Gil. |
| Fornecedor e Hotel (Fornecedor de Serviço) | Dois nomes no texto, dois cadastros no PaxPro | Buscar cada nome no campo correspondente e conferir a opção selecionada. Se houver duas opções plausíveis, pedir que Gil identifique o cadastro correto. |
| Emissão, Reserva e Acomodação | Data de emissão, código e acomodação informados no texto | Preencher **Emissão** em 07/12/2026, **Reserva** com o código do fornecedor e **Acomodação** com Double. O PaxPro atribui o número interno ao gravar a venda. |
| Categoria e Regime | Categoria e alimentação no texto | Selecionar **Standard** e **Café da Manhã** nas respectivas buscas. Ambos os campos foram anteriormente observados como obrigatórios no formulário. |
| Check-in, Check-out e Diária(s) | Datas do texto e cálculo do PaxPro | Selecionar as datas no calendário, reler os dois campos e conferir o cálculo. Horários ausentes ficaram em branco. |
| Serviços inclusos | Sem informação adicional | O campo opcional ficou vazio. O café da manhã já estava indicado em **Regime**. |
| Valores do cliente e do fornecedor | Sem valores na confirmação fictícia | A entrada financeira ficou fora deste ensaio. Falta saber de onde Gil obtém esses valores e quais deles Denise precisa para o fechamento. |

O [inventário de campos da tela](../../paxpro/vendas/nova-venda.md#campos-sinalizados-como-obrigatórios-no-formulário) registra os controles marcados como obrigatórios no navegador. A gravação confirmou que esta combinação de dados foi aceita. Falta verificar quais omissões geram uma mensagem de erro.

## Resultado observado em 07/12/2026

| Passo ou decisão | Resultado no rascunho | Revisão pendente |
| --- | --- | --- |
| Selecionar os cadastros | Nas duas fichas, a busca permitiu selecionar fornecedor, hotel, categoria e regime. Os quatro nomes continuaram correspondendo às opções escolhidas após o restante do preenchimento. | Validar com Gil o que ela faz quando o nome do e-mail é abreviado ou corresponde a mais de um cadastro. |
| **A · Entrada e saída informadas** | Os dois campos de data começaram vazios. Ao selecionar a entrada em **10/01**, a saída passou a **10/01**. Após selecionar **13/01** no check-out, a tela exibiu **3** diárias. | A gravação e a reabertura deste caso estão documentadas abaixo. |
| **B · Saída ausente no e-mail** | Em outro formulário vazio, foi selecionada apenas a entrada em **10/01**. Ao terminar a ficha, o check-out exibia **10/01/2027** e **Diária(s)** estava vazio. Isso ocorreu sem informar uma data de saída. | Guilherme confirmou a regra de validar os dados necessários. A ferramenta deve sinalizar a falta da saída e aguardar a data confirmada por Gil antes de considerar a ficha pronta. Implementação e teste dessa mensagem pendentes. |
| Sair dos dois rascunhos | Em ambos os casos, **Voltar** abriu a confirmação de descarte e devolveu ao painel de Vendas. | A extração automática do texto e a mensagem de pendência da ferramenta continuam por testar. |

Uma tentativa de localizar o hotel pelo nome inteiro atingiu o tempo limite de espera. Ao repetir a busca pelo prefixo e conferir a correspondência completa na lista, a seleção funcionou. O fluxo proposto deve aguardar uma opção identificável antes de avançar. [Teste anterior das datas e da busca de hotel](../../paxpro/vendas/hospedagem.md#campos-e-comportamento-observado)

## Teste de gravação e reabertura

**Concluído em 07/12/2026 na conta da Gil.** Foi gravada uma venda com um item **Diária de hospedagem**, usando as datas e os cadastros do exemplo A. O viajante foi **Teste Hospedagem** e o localizador foi `TESTE-HOSP-0712-2304`.

1. **Vendas → Buscar Venda → Reserva/Localizador.** Antes da criação, a busca pelo código retornou zero cartões.
2. **Nova venda → Diária de hospedagem → Salvar venda → Ok.** A ficha tinha totais zerados. O PaxPro avisou que salvar resultaria no fechamento da venda. Após a confirmação, exibiu “Venda salva com sucesso.” e atribuiu o número **127**.
3. **Voltar → Buscar Venda.** A busca pelo mesmo localizador retornou um cartão, **Venda 127**. A pesquisa por **No. Venda** também encontrou esse cartão. A hospedagem foi reaberta por **Editar**.
4. **Conferência na ficha reaberta.** Os 12 campos comparados corresponderam ao preenchimento: fornecedor, hotel, categoria Standard, regime Café da Manhã, acomodação Double, emissão em 07/12/2026, entrada em 10/01/2027, saída em 13/01/2027, 3 diárias, localizador e os dois campos de nome do viajante. O total bruto e o líquido exibiam **0,00**. O viajante também aparecia em **Responsável pela compra**. O teste terminou nessa consulta.

Em uma execução futura, se o resultado do salvamento for incerto, buscar o localizador e conferir a ficha antes de repetir a operação. Isso evita duplicar a venda se a gravação tiver sido concluída.

O caminho de criação e reabertura foi validado na interface com Playwright. O fluxo segue **Em revisão** para Guilherme avaliar o resultado antes da publicação do playbook. Na rotina da agência, falta confirmar com Gil quando se abre uma venda do zero, como ela identifica o comprador e quais valores precisa lançar para o financeiro. [Escopo da demo que parte de uma venda existente](../../specs/hospedagem-paxpro.md)
