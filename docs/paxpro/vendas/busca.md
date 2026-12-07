# Painel e busca de vendas

[Voltar ao índice de Vendas](README.md)

## Painel de Vendas

O painel em `/sale/home/` dá acesso a **nova venda pacote**, **nova venda** e **nova importação**. Exibe indicadores de vendas abertas e fechadas e totais monetários com filtros de moeda e de período (**De** e **Até**).

Em **Vendas Abertas e Fechadas**, use **Buscar Venda**. A área reúne as abas **Pesquisa**, **Últimas**, **Vendas abertas**, **Pendências (cliente)**, **Pendências (fornecedor)**, **Não embarcados** e **Em viagem**.

## Pesquisar e conferir uma venda

- Com o número do registro no PaxPro em mãos, use **No. Venda**. Para buscar pelo código associado à reserva, use **Reserva/Localizador**.
- Para restringir por datas, escolha em **Por Data** entre **Venda**, **Emissão**, **Início** e **Retorno**. Preencha **De** e **Até** conforme o recorte desejado.
- Os demais filtros observados foram **Total Min./Max.**, **Passageiro**, **Responsável pela compra**, **Grupo**, **Fornecedor de Serviço**, **Produtos**, **Consultor**, **Fornecedor** e **Pacote**. No caso de hospedagem, **Produtos → Diária de hospedagem** restringe a pesquisa ao tipo de produto.
- Acione **Buscar Vendas** para consultar ou **Limpar Busca** para refazer os critérios.

Os cartões exibem o número da venda, **Criada em**, datas de viagem, indicadores financeiros e de embarque. Também oferecem **Editar**, **Clonar Venda** e ações financeiras de fornecedor e cliente. Confira o número exibido antes de abrir **Editar**.

**Ver mais dados** carrega mais cartões. **Sem mais resultados** marca o fim da lista e apareceu tanto numa pesquisa que retornou um cartão quanto numa pesquisa vazia. Para saber se houve correspondência, conte os cartões e confira os números exibidos.

```mermaid
flowchart TD
    A["Vendas → Buscar Venda"] --> B{"Tem o número da venda no PaxPro?"}
    B -->|Sim| C["Preencher No. Venda"]
    B -->|Não| D["Selecionar os filtros disponíveis para a consulta"]
    C --> E["Acionar Buscar Vendas"]
    D --> E
    E --> F["Conferir os cartões e os números exibidos"]
    F --> G{"O cartão procurado está na lista?"}
    G -->|Sim| H["Abrir Editar no cartão conferido"]
    G -->|Não| I{"Ver mais dados está disponível?"}
    I -->|Sim| J["Carregar mais cartões"]
    J --> F
    I -->|Não| K["Rever os critérios da busca"]
```

## Como ler o histórico

**Criada em** é a data de criação do registro exibida no cartão. Para contar lançamentos por mês de criação, percorra as páginas, conte cada número de venda uma vez e agrupe os cartões pelo mês de **Criada em**. Para um recorte por emissão ou datas de viagem, selecione o critério correspondente em **Por Data**.

Em 04/12/2026, a inspeção percorreu a listagem sem filtro de produto, deduplicou os registros pelo número da venda e examinou o período de dezembro de 2025 a novembro de 2026 pela data **Criada em**. Esse recorte representa os lançamentos visíveis no PaxPro naquela consulta. O volume de e-mails de confirmação exige uma fonte própria.

Dos 126 números distintos encontrados na listagem consultada, **6** tinham data de criação dentro desses 12 meses. Foram 2 em dezembro de 2025, 1 em março de 2026, 1 em maio e 2 em julho. Nos demais meses do recorte, a contagem foi zero.

## Evidência e limites

A interface exibiu o painel, as abas, os filtros, os cartões e a paginação. Na busca por **No. Venda**, um número conhecido devolveu um cartão com o mesmo número. Um número fictício sem correspondência devolveu zero cartões. A lista histórica é uma observação pontual da agência. A inspeção ficou restrita à consulta e à abertura de venda para leitura. As ações de clonagem e financeiras ficaram sem teste.
