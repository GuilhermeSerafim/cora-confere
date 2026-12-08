# DEMO-02 · Cancelar uma venda de teste

Quem opera o aplicativo solicita o cancelamento de uma venda fictícia identificada pelo número e pelos dados da reserva. O caso da demonstração cobre uma hospedagem, um viajante e nenhum título financeiro nos lados do cliente e do fornecedor. A venda permanece no histórico do PaxPro. [Playbook de cancelamento](../../playbooks/cancelar-venda-de-teste/cancelar-venda-de-teste.md)

## Cenários de aceite

| Condição inicial | Ação | Resultado esperado |
| --- | --- | --- |
| A conversa tem o resultado da criação de uma venda fictícia | Pedir “cancele essa venda”. | O aplicativo identifica a hospedagem por hóspede, hotel, datas e número e pergunta se pode cancelá-la no PaxPro. A resposta afirmativa autoriza o cancelamento dessa venda. Uma recusa encerra o pedido antes de qualquer alteração. |
| A venda de teste está ativa e identificada. Os dois financeiros estão sem títulos. | Solicitar o cancelamento pelo aplicativo. | A ferramenta cancela a hospedagem, salva e busca novamente pelo número. Exibe a conclusão quando o cartão correspondente traz o título de teste e **CANCELADA**. |
| A venda correta já consta como **CANCELADA** | Solicitar o cancelamento outra vez. | A ferramenta informa o estado e o número da venda e encerra a operação. |
| A identificação diverge, há itens ou viajantes inesperados, ou um dos financeiros tem título ou situação incerta | Solicitar o cancelamento. | A ferramenta pausa antes de remover viajantes ou produtos e informa o motivo. Se houver título, indica em qual lado ele apareceu e preserva o lançamento financeiro. |
| O retorno da gravação se perdeu | Conferir o resultado pelo número da venda. | A ferramenta consulta o cartão antes de repetir qualquer ação. Se o número, o título ou o status não puderem ser confirmados, informa que o cancelamento está pendente de conferência. |

**Aceite no aplicativo instalado: pendente.** Esta capacidade pode ser testada com uma venda fictícia elegível já identificada. Na apresentação de ponta a ponta, a entrada será a venda criada na mesma execução do aplicativo. [Roteiro no Windows](../demonstracao-windows/aceite.md)

## Teste de DEMO-02

Em 08/12/2026, a busca por número identificou a venda **127 — TESTE HOSPEDAGEM**, com uma hospedagem, um viajante, localizador `TESTE-HOSP-0712-2304` e valor de R$ 0,00. A transcrição foi comparada com a execução na conta da agência. [Aula de cancelamento](../../context/cancelamento-de-vendas.txt) · [Procedimento de cancelamento](../../playbooks/cancelar-venda-de-teste/cancelar-venda-de-teste.md)

| Trecho da aula | Resultado na venda 127 |
| --- | --- |
| 00:17–00:45 · Conferência financeira | **Financeiro Cliente** no cartão abriu o sumário sem linhas e com **Total de títulos 0,00**. O atalho no rodapé da ficha e a troca para **Pagamento Fornecedor Agência** pediram para salvar e fechar. O primeiro aviso foi dispensado. A troca para o fornecedor foi confirmada e gravou a venda antes das remoções. O resumo do fornecedor mostrou **Títulos 0,00** e nenhuma linha para a reserva. |
| 00:58–01:25 · Viajante, produto e gravação | Após remover o viajante, o nome continuou visível com **Contato desabilitado, reabilitar?**. Ao cancelar o produto, o comando mudou para **Reabrir**. O salvamento final pediu confirmação de fechamento e exibiu **Venda salva com sucesso.** |
| 00:03–00:15 e 01:26–01:32 · Histórico | Uma nova busca por número retornou um único cartão cinza, com o mesmo número, título e status **CANCELADA**. [Captura do cartão após o teste](../../playbooks/cancelar-venda-de-teste/imagens/venda-cancelada.png) |

**Limite do teste.** A aula menciona **Pago** e a lixeira dos títulos. A transcrição entre 00:34 e 00:39 é ambígua sobre a baixa. Como a venda 127 não tinha títulos, seguem em aberto a ordem da baixa e da exclusão, o efeito nas parcelas e os casos com vários produtos ou viajantes. O cancelamento verificado foi o do registro no PaxPro. Pedidos ao hotel e devoluções de dinheiro são operações separadas.
