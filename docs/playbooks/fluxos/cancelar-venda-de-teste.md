# Cancelamento de uma venda de teste no PaxPro

**Revisão técnica de 08/12/2026.** Caminho confirmado para uma venda fictícia com uma hospedagem, um viajante e nenhum título financeiro lançado. O caso com títulos permanece em revisão. O cancelamento tratado aqui é o do registro no PaxPro. Uma solicitação ao hotel ou uma devolução ao cliente exigem outra operação.

## Da aula à interface atual

```mermaid
flowchart TD
    A["Identificar a venda fictícia pelo número e pela reserva"] --> B{"Situação do cartão"}
    B -->|Já cancelada| C["Registrar o status e encerrar"]
    B -->|Ativa| D{"Há títulos no financeiro do cliente ou do fornecedor?"}
    D -->|Sim ou dúvida| E["Pausar antes de alterar o financeiro"]
    D -->|Nenhum nos dois lados| F["Remover o viajante, cancelar a hospedagem e salvar"]
    F --> G["Buscar pelo número e conferir CANCELADA no cartão"]
```

| Ordem e fonte | Orientação da aula | Verificação na venda fictícia 127 |
| --- | --- | --- |
| 1 · 00:03–00:15 | A venda cancelada permanece no histórico. | Antes do teste, a busca por número devolveu um cartão com o título **TESTE HOSPEDAGEM** e valor R$ 0,00. O localizador na ficha era `TESTE-HOSP-0712-2304`. |
| 2 · 00:17–00:45 | Conferir os títulos de recebimento e pagamento. A aula aponta **Pago** e a lixeira para o caso com títulos. | No cartão, **Financeiro Cliente** abriu **Pagamento Cliente Agência**. O sumário indicou **Total de títulos 0,00**, sem linhas lançadas. Ao passar para **Pagamento Fornecedor Agência**, o PaxPro pediu confirmação para salvar e fechar. Após **Ok**, o **Resumo Fornecedor (BRL)** mostrou **Títulos 0,00** e nenhuma linha de título para a reserva. |
| 3 · 00:58–01:13 | Voltar à venda e usar a lixeira de cada viajante. | **Voltar Venda → Remover Viajante → Ok**. O nome permaneceu na tela com a mensagem **Contato desabilitado, reabilitar?**. Isso permite verificar que a remoção foi aplicada ao viajante da hospedagem. |
| 4 · 01:13–01:25 | Clicar no X da barra de cada produto e salvar. | No único item, **Cancelar → Ok** mudou o ícone para **Reabrir**. Em **Salvar venda**, o PaxPro avisou que a venda seria fechada. Após **Ok**, exibiu **Venda salva com sucesso.** |
| 5 · 01:26–01:32 | Voltar ao menu de vendas e conferir o cartão cinza com o status de cancelamento. | Nova busca por **No. Venda 127** retornou um cartão cinza com **TESTE HOSPEDAGEM** e **CANCELADA**. O número continuou consultável. |

A consulta pelo atalho **Pagamento Cliente Agência** no rodapé da ficha também pediu para salvar e fechar a venda. O teste dispensou esse aviso e entrou pelo cartão para ler primeiro o financeiro do cliente. Na troca para o financeiro do fornecedor, o teste autorizou a gravação intermediária. Ela ocorreu antes da remoção do viajante e do cancelamento do item.

## Caminho financeiro ainda em revisão

Um título é um lançamento de valor a receber ou a pagar. A tarifa da hospedagem e o total dos títulos são informações diferentes. A transcrição automática fica ambígua entre 00:34 e 00:39 ao descrever a baixa. A aula indica conferir **Pago** e usar a lixeira de cada título. Não houve título nesse teste para observar os rótulos, o efeito sobre as parcelas ou a ordem exata da baixa e da exclusão. O SOP da demonstração encerra esse caminho antes de qualquer alteração financeira.

A aula também descreve repetir a remoção para todos os viajantes e produtos. A execução prática cobriu apenas uma hospedagem com um viajante. Uma busca incerta, um produto adicional ou uma pessoa diferente exige conferir a identidade e o escopo antes de alterar a venda.

[Transcrição da aula](../../context/cancelamento-de-vendas.txt) · [Telas financeiras observadas](../../paxpro/vendas/conferencia-e-financeiro.md) · [Registro da criação da venda de teste](criar-venda-hospedagem.md)
