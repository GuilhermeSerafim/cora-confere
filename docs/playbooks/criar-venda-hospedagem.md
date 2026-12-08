# Criar uma venda de hospedagem no PaxPro

Procedimento operacional · 6 passos · 08/12/2026 · Responsável pela execução: operador de Vendas da agência

Use este procedimento quando a agência já vendeu a hospedagem e precisa criar a venda no PaxPro. Tenha em mãos a confirmação do fornecedor. Este fluxo cobre uma venda com um item **Diária de hospedagem** e um viajante.

**Concluído quando** a busca encontra a venda pelo número atribuído, a ficha reabre e os dados da hospedagem conferem com a confirmação.

**Se a hospedagem já estiver cadastrada**, mostre o nome do hóspede, o hotel e as datas da estadia. Diga que a reserva já está no PaxPro. Deixe o número da venda no fim da mensagem para consulta.

```mermaid
flowchart LR
  A["Buscar só pelo localizador"] --> B{"A hospedagem já existe?"}
  B -->|Sim| C["Mostrar qual hospedagem já está cadastrada"]
  B -->|Dúvida| G["Mostrar a diferença e perguntar à Gil"]
  B -->|Não| D["Nova venda → Diária de hospedagem"]
  D --> E["Revisar e salvar"]
  E --> F["Reabrir e conferir"]
```

## Antes de abrir a venda

Use uma sessão do PaxPro na conta certa, com acesso a **Vendas**. Peça à agência os dados que faltarem para identificar a reserva.

| Entrada | De onde vem e como usar |
| --- | --- |
| `conta_paxpro` | Conta indicada para o lançamento. Confira o nome da agência na sessão aberta. |
| `confirmacao` | E-mail ou documento do fornecedor. Identifique operadora, hotel, viajante, emissão, reserva, datas e acomodação. |
| `modo` | Use `rascunho` para revisar. Use `gravar` quando o operador autorizar salvar aquela venda naquela conta. |
| `pasta_execucao` | Pasta privada opcional para o registro da execução assistida. Anote o número da venda e o resultado da conferência. |

## 1. Procurar a reserva

Gil cola a confirmação. Na conta da agência, a ferramenta abre **Vendas → Buscar Venda**. Antes da busca, remove os filtros que restringem os resultados, caso estejam preenchidos. Por exemplo, limpa **De** e **Até** se houver um período selecionado. Em **Reserva/Localizador**, informa o código da confirmação e confere que ele é o único critério ativo. Só então clica uma vez em **Buscar Vendas**.

![Filtro usado para buscar a confirmação do fornecedor.](imagens/criar-venda-hospedagem/buscar-reserva.png)

**A busca encontrou uma venda.** Cada cartão representa uma venda. No cartão encontrado, clique em **Editar** e compare o localizador, o hotel, as datas e o viajante com a confirmação.

**A hospedagem já está no PaxPro.** Encerre a criação e informe o resultado. Com dados fictícios, a mensagem seria “A hospedagem de Ana Lima no Hotel Aurora, de 10 a 13 de janeiro de 2027, já está cadastrada. Você não precisa lançá-la de novo.” A referência **Venda nº 321 no PaxPro** aparece abaixo. Na ferramenta, use os dados da reserva encontrada.

**Um dado do e-mail difere do cadastro.** Mostre o que coincide e a diferença entre as duas fontes. Se a saída divergir, pergunte “Encontrei uma hospedagem de Ana Lima no Hotel Aurora com entrada em 10 de janeiro de 2027. No e-mail, a saída é dia 13. No PaxPro, é dia 14. É a mesma hospedagem?” Ofereça **É a mesma hospedagem**, **É outra hospedagem** e **Vou conferir depois**.

Se for a mesma, avise que a hospedagem já existe e encerre a criação. Se for outra, descarte essa opção e confira os demais resultados antes de seguir. Se a pessoa preferir conferir depois, deixe o lançamento pendente. Uma resposta sobre a identidade da reserva não altera os dados da venda.

**Há várias hospedagens parecidas.** Mostre uma opção por hospedagem, com hóspede, hotel e datas. Destaque o dado que distingue as opções e acrescente o localizador se ele ajudar. Inclua **Nenhuma dessas** e **Vou conferir depois**. Deixe o número de cada venda como referência secundária.

**A busca terminou sem encontrar a reserva.** Quando a lista terminar de carregar e mostrar zero cartões, siga para **Vendas → Nova venda → Diária de hospedagem**. O localizador já foi conferido antes da busca. Se o PaxPro der erro ou a lista não carregar, pause antes de criar a venda. A mensagem **Sem mais resultados**, sozinha, também aparece em buscas que encontraram cartões.

## 2. Iniciar uma nova venda e escolher o produto

No painel de **Vendas**, clique em **Nova venda** para abrir um cadastro em branco. Confira **Data da venda** e **Consultor**. No campo **Selecione o item de venda**, escolha **Diária de hospedagem**. O PaxPro exibe os campos do hotel e a seção **Viajante**. A venda fica em rascunho até a confirmação em **Salvar venda**.

![Ação que abre uma venda do zero.](imagens/criar-venda-hospedagem/nova-venda.png)

![Produto que abre os campos da estadia.](imagens/criar-venda-hospedagem/produto.png)

## 3. Preencher os dados da hospedagem

| Campo no PaxPro | O que fazer |
| --- | --- |
| **Fornecedor** e **Hotel (Fornecedor de Serviço)** | Selecione a operadora no primeiro campo e o estabelecimento no segundo. Escolha os cadastros na lista. Se a busca falhar, use parte do nome e confira o nome completo. |
| **Emissão** e **Reserva** | Copie a data da confirmação e o localizador do fornecedor. O PaxPro atribui o número interno da venda ao salvar. |
| **Check-in**, **Check-out** e **Diária(s)** | Selecione as duas datas no calendário. Releia as datas e compare as diárias com o período da estadia. |
| **Acomodação**, **Categoria** e **Regime** | Selecione o tipo de quarto, a categoria e o plano de alimentação da confirmação. |
| Horários e **Serviços inclusos** | Preencha os detalhes presentes na confirmação. No teste, esses campos puderam ficar em branco. |

![De 10 a 13 de janeiro, o PaxPro calculou três diárias.](imagens/criar-venda-hospedagem/datas-e-diarias.png)

**Se a saída estiver ausente**, peça a data e aguarde. Ao selecionar a entrada, o PaxPro pode copiar a mesma data para a saída. **Se dois cadastros parecerem corretos**, mantenha a ficha em rascunho até identificar qual usar.

## 4. Conferir o viajante e revisar a ficha

Na seção **Viajante**, preencha **Nome** e **Sobrenome** como constam na confirmação. Releia os cadastros selecionados, as datas, o localizador e os totais antes de salvar. Uma divergência volta para quem conhece a reserva.

![Nome e sobrenome do viajante fictício usado no teste.](imagens/criar-venda-hospedagem/viajante.png)

**Responsável pela compra.** No teste, o PaxPro exibiu o hóspede também como comprador ao reabrir a venda. Confira o comprador quando houver uma indicação no documento. A regra de perguntar automaticamente à agência quando só consta o hóspede ainda está em aberto.

**Valores.** O teste foi feito com totais zerados. Para uma venda com valores a lançar, confirme os dados e o procedimento financeiro com a agência antes de salvar.

## 5. Salvar a venda uma vez

Em modo **rascunho**, termine na revisão. Se quiser descartar a ficha, clique em **Voltar** e confirme o aviso de descarte.

Em modo **gravar**, clique em **Salvar venda**. O PaxPro avisa que salvar resultará no fechamento da venda. Confira que é a ficha certa e clique em **Ok**. Aguarde **Venda salva com sucesso** e anote o número atribuído.

![Botão que inicia a gravação e abre o aviso de fechamento.](imagens/criar-venda-hospedagem/salvar-venda.png)

## 6. Reabrir e conferir o que ficou gravado

Depois de salvar, volte a **Vendas → Buscar Venda**. Desta vez, a consulta serve para confirmar a gravação. Deixe apenas **No. Venda** preenchido com o número atribuído pelo PaxPro. Clique em **Buscar Vendas**, confira o número no cartão e abra **Editar** para reabrir a venda.

![Cartão encontrado na busca pela venda fictícia.](imagens/criar-venda-hospedagem/venda-encontrada.png)

Compare os 12 campos: fornecedor, hotel, emissão, reserva, entrada, saída, diárias, acomodação, categoria, regime, nome e sobrenome. Confira também quem aparece como **Responsável pela compra**. Registre o número da venda e eventuais diferenças.

![Localizador na ficha reaberta da venda 127.](imagens/criar-venda-hospedagem/reserva-reaberta.png)

## Se a gravação ficar incerta

Se você já clicou em **Salvar venda** e não sabe se a gravação terminou, pesquise pelo localizador. Mesmo se a lista vier vazia, mantenha a criação em pausa. Confira os filtros e a mensagem de erro antes de qualquer nova tentativa. O PaxPro pode já ter gravado a venda.

```mermaid
flowchart TD
  C{"Resultado da busca"}
  C -->|Um compatível| D["Clicar em Editar e conferir os 12 campos"]
  C -->|Vários ou divergentes| E["Mostrar as vendas e pedir conferência"]
  C -->|Nenhum| F["Rever filtros e mensagem de erro"]
```

## Exemplo conferido · venda 127

Em **07/12/2026**, a pesquisa por `TESTE-HOSP-0712-2304` retornou zero cartões. Foi aberta uma nova hospedagem com emissão em 07/12/2026, entrada em 10/01/2027 e saída em 13/01/2027. A ficha mostrou **3 diárias**.

O viajante era **Teste Hospedagem**. A acomodação era **Double**, a categoria **Standard** e o regime **Café da Manhã**. A operadora e o hotel vieram de cadastros existentes. O total bruto e o líquido ficaram em **0,00**.

Após **Salvar venda → Ok**, o PaxPro atribuiu o número **127**. A busca pelo localizador retornou um único cartão. A busca pelo número encontrou a mesma venda. Os 12 campos conferiram após a reabertura. O teste validou a operação na interface via Playwright. A extração do e-mail por IA e o aviso automático de dado ausente seguem por implementar.

[Registro do teste e do ensaio com a saída ausente](fluxos/criar-venda-hospedagem.md) · [Guia dos campos de hospedagem](../paxpro/vendas/hospedagem.md)
