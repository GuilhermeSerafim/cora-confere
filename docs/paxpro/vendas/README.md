# Como funciona Vendas no PaxPro

Use este inventário para escolher o caminho conforme a operação. **Vendas** concentra registros, itens e viajantes. No painel há três entradas para lançamento. A busca permite reabrir registros e acessar os detalhes financeiros.

```mermaid
flowchart TD
  V["Painel Vendas"] --> Q{"Qual é a operação?"}
  Q -->|Consultar ou editar| B["Buscar Venda → cartão → Editar"]
  Q -->|Lançar manualmente| N["nova venda → cabeçalho"]
  Q -->|Vender pacote cadastrado| P["nova venda pacote → escolher Pacote"]
  Q -->|Trazer venda do fornecedor| I["nova importação → integrador"]
  B --> T["Identificar item e viajante"]
  N --> T
  B --> F["Consultar financeiro pelo cartão"]
  T --> R["Conferir resumos e totais"]
  R --> S["Salvar venda disponível"]
  R --> F
```

| Área explorada | O que se consegue aprender |
| --- | --- |
| [Painel e busca](busca.md) | Escolher período e critérios, paginar e identificar a venda antes de editar. |
| [Nova venda passo a passo](nova-venda.md) · [Fluxogramas no navegador](nova-venda.html) | Acompanhar as 12 fichas, os campos condicionais, os trechos, os viajantes e o aviso de fechamento. |
| [Venda, pacote e viajantes](venda-e-viajantes.md) | Distinguir o cabeçalho da venda, seus itens e seus viajantes. Entender quando o cadastro de pacote é a entrada apropriada. |
| [Catálogo dos 12 produtos](produtos.md) | Comparar as telas e identificar onde cada tipo registra reserva, serviço, deslocamento ou período. |
| [Hospedagem](hospedagem.md) | Preencher o serviço certo, conferir o hotel sugerido e verificar datas e diárias. |
| [Importação por integrador](importacao.md) | Distinguir nova importação da entrada pelo registro existente e identificar os dados solicitados. |
| [Conferência, documentos e pagamentos](conferencia-e-financeiro.md) | Comparar os dois resumos, reconhecer as opções de documentos e localizar as três relações financeiras. |

## Evidência e limites

Observações da interface da agência em 04 e 07/12/2026. Os guias indicam se o controle foi identificado, aberto ou exercitado em um formulário sem gravação. O guia de **Nova venda** inclui as mensagens observadas ao confirmar **Salvar venda** com a rede bloqueada. Persistência, emissão e movimentação financeira exigem verificação própria. A sequência praticada por Gil fora do sistema permanece em aberto.
