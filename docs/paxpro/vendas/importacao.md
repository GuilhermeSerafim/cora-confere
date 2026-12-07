# Importação de vendas por integrador

A integração nativa merece ser conferida antes de automatizar uma confirmação por texto. O PaxPro oferece uma entrada **nova importação** no painel. Dentro de uma venda existente, **Importar** abriu **Importação de Vendas** com o número daquela venda na navegação. Isso permite identificar a origem da operação; o tratamento dado aos produtos depois de avançar segue em aberto.

```mermaid
flowchart TD
  O{"Onde o operador começa?"} -->|Painel Vendas| N["nova importação"]
  O -->|Venda aberta| E["Importar"]
  E --> T["Importação de Vendas com referência à venda"]
  N --> I["Escolha do integrador"]
  T --> I
  I --> D["Conferir os campos solicitados na tela"]
  D --> A["Data da venda e Identificador da venda"]
  A --> F["Avançar disponível"]
  I -.-> G["Link para gerenciar credenciais da integração"]
```

Na etapa inspecionada apareciam os nomes **CATIVA**, **e-htl**, **RexturAdvance** e **Transpac**, os campos **Data da venda** e **Identificador da venda** e as ações **Cancelar** e **Avançar**. A tela também oferecia um link para gerenciar as credenciais das integrações. Os nomes listados identificam opções da sessão observada. Disponibilidade para uma agência, cobertura por produto e campos exigidos por cada integrador precisam de evidência própria.

Para o piloto de hospedagem, três dados podem coexistir: o número da venda no PaxPro, a **Reserva** no item e o **Identificador da venda** solicitado na importação. A tela não demonstra que os três aceitam o mesmo valor. Quando o insumo for apenas um e-mail de hotel, a [ficha da hospedagem](hospedagem.md) descreve o caminho manual já verificado.

## Evidência e limites

Em 04/12/2026 abrimos a primeira etapa pelas duas entradas. Pelo painel, a tela abriu em `/import/sale`; dentro da venda, a navegação incluiu o parâmetro `n` com o número do registro. Em ambas apareceram a escolha de integrador, Data da venda, Identificador da venda e Avançar. Nenhuma credencial foi consultada e nenhuma importação foi submetida. Prévia, criação ou mesclagem de itens, conflitos, duplicidade e repetição da importação continuam sem verificação. [Inventário de Vendas](README.md)
