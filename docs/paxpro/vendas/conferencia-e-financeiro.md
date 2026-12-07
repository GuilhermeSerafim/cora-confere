# Conferência, documentos e pagamentos da venda

Uma venda com vários itens pode ser conferida por dois critérios. **Resumo Pax** abriu **Resumo da Venda por Pax**. **Resumo Produto** abriu **Resumo da Venda por Produto**. Ambos mostraram **Valor Tarifa**, **Valor Bruto**, **Valor Líquido** e **Resultado** na moeda da venda. Use a primeira visão para conferir os valores por viajante e a segunda para localizar o produto em que eles aparecem.

```mermaid
flowchart TD
  V["Venda existente"] --> R{"O que conferir?"}
  R -->|Viajante| P["Resumo Pax"]
  R -->|Item| I["Resumo Produto"]
  P --> T["Comparar valores e retornar à venda"]
  I --> T
  R -->|Documento| D["Seletor de documentos da venda"]
  R -->|Financeiro| F{"Quais partes participam?"}
  F -->|Cliente e agência| A["Sumário → pagante → título e parcelas"]
  F -->|Cliente e fornecedor| B["Produto → total e restante → Adicionar Pagamento"]
  F -->|Fornecedor e agência| C["Restante → título → parcela e vencimento"]
  A --> S["Salvar Venda disponível"]
  B --> S
  C --> S
```

### Conferir serviços e documentos

O rodapé da edição exibe **Total Bruto**, **Total líquido**, **Taxas** e **Resultado Total**. O seletor de documentos da venda oferecia **Confirmação de Reserva**, **Contrato**, **Voucher**, **Recibo**, **Não Contratação de Seguro** e **Venda**. No cabeçalho, **Voucher Status** acompanha a situação do voucher. O nome **Confirmação de Reserva** nesse seletor designa uma opção de documento da venda. A confirmação recebida do fornecedor é o insumo que a futura automação irá ler.

### Percursos financeiros verificados

| Tela aberta | O que aparece | O que conferir |
| --- | --- | --- |
| **Pagamento Cliente Agência** | O atalho **Financeiro Cliente** do cartão abriu o sumário, com **Total de títulos**, **% de títulos**, pagante, centro de custo, moeda, valor total, forma de pagamento, produtos e **Adicionar Novo Título**. | Em cada parcela aparecem valor, multa/encargo, líquido, vencimento, indicador **Pago**, data de pagamento, conta e anexo. |
| **Pagamento Cliente Fornecedor** | A tela distribui os dados por produto. Na venda examinada havia blocos com **Total Produto**, **Restante** e **Adicionar Pagamento**. | Identificar o produto correspondente antes de interpretar o restante. A tela mostra também **Voltar Venda** e **Salvar Venda**. |
| **Pagamento Fornecedor Agência** | A tela apresenta **Restante** e **Adicionar Novo Título**. Nos controles de parcela aparecem **Forma pagto**, **N.Parcelas**, valor, multa/encargo, líquido, vencimento, **Pago**, data e conta. | Localizar o bloco do fornecedor e distinguir o valor da parcela de seu estado de pagamento. |

As três telas foram abertas para leitura na mesma venda, usando a navegação financeira do PaxPro. A interface da venda traz um aviso de que a existência de um título pode impedir alterações. Para a demo, isso justifica prever o caso de uma venda já vinculada ao financeiro. O alcance do bloqueio por campo ou por produto ainda precisa ser verificado.

## Evidência e limites

Inspeção em 04/12/2026. Os dois resumos foram abertos e fechados. Os seletores, totais e telas financeiras foram lidos. A emissão de documentos, criação e baixa de títulos, marcação de **Pago**, gravação e conciliação ficaram fora do teste. A interface exibe os totais, mas a inspeção não determina as fórmulas usadas para comissão, líquido ou resultado. [Inventário de Vendas](README.md)
