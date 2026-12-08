# Cancelar uma venda de teste de hospedagem no PaxPro

## Overview

Cancel one authorized fictitious sale in PaxPro with one lodging item, one traveler and no financial titles on either side. A completed cancellation has the same sale number and test title on a card marked **CANCELADA** after a fresh search. Report the result in Brazilian Portuguese.

## Parameters

- **conta_paxpro** (required): Agency shown in the authenticated session, identified by the operator.
- **venda_teste** (required): Test creation receipt or operator-supplied sale number, test title, booking reference, traveler and stay dates that identify the target of the authorized cancellation.
- **pasta_execucao** (optional, default: private local case folder): Directory for a checkpoint keyed by agency and sale number. Reuse it on resume.

**Constraints for parameter acquisition:**

- If all required parameters and authorization are available, You MUST proceed. Existing authorization that covers this test applies.
- If required inputs are missing, You MUST request them together using the exact parameter names.
- You MUST confirm the operation is cancellation of a fictitious PaxPro record in {conta_paxpro}. A real supplier cancellation, refund or financial reversal is a separate operation.

## Steps

### 1. Localizar e identificar a venda

Read any checkpoint in `{pasta_execucao}/registro.md`. In the verified account, use **Vendas → Buscar Venda**. Clear competing search criteria, enter only the exact **No. Venda** from {venda_teste} and select **Buscar Vendas**. Match the card number and title.

**Constraints:**

- If the one matching card already displays **CANCELADA**, You MUST report that it is already cancelled, record its number and stop before opening any editing control.
- For an active card, You MUST open **Editar** and match the booking, traveler and dates to the creation receipt. Verify exactly one manual lodging item and one traveler. Return to the card without changing data.
- You MUST pause on an absent or ambiguous result, a mismatch, an unexpected item or traveler, or an account mismatch. You MUST NOT alter a candidate because its number alone does not establish the intended active booking.
- You MUST keep only the sale number, stage, relevant UI result and pending action in the private checkpoint. On resume, resolve any pending save or cancellation from the current card and item states before attempting an action again.

### 2. Conferir títulos do cliente e do fornecedor

From the matching card open **Financeiro Cliente**. In **Pagamento Cliente Agência** inspect **Total de títulos** and all visible title or installment rows. Open **Pagamento Fornecedor Agência**, inspect **Títulos** in the supplier summary and inspect the title rows for this reservation.

**Constraints:**

- You MUST check both screens have loaded and record the result for each. Zero totals and no title or installment rows are required for this branch.
- If navigation prompts to save and close the sale, You MUST confirm the target and the actual prompt before acknowledging it under the test authorization. This is an intermediate save. Continue to the intended screen and verify the sale number.
- If either side shows a title, paid installment, unexplained balance or unreadable state, You MUST report the side and pause before removal. You MUST NOT add or delete titles, change **Pago** or reverse a settlement because the financial branch has not been validated by this demonstration.

### 3. Remover o viajante da hospedagem

Use **Voltar Venda**. Inside the verified lodging item select the test traveler and **Remover Viajante**. Read the removal prompt and confirm **Ok**.

**Constraints:**

- You MUST first verify the same sale, item and traveler. Record **Contato desabilitado, reabilitar?** or an equivalent unambiguous disabled state before continuing.
- If the verified traveler is already disabled, You MUST keep that state and continue to the product check. The name may remain visible.
- You MUST NOT select **Reabilitar** because it would reverse the intended change. If the control or outcome is unclear, pause and record the visible state.

### 4. Cancelar o produto e salvar

On the verified lodging item's header, select the X marked **Cancelar**. Read the item warning and confirm **Ok**. Verify the action changes to **Reabrir**. If the lodging item already has this state on resume, preserve it.

**Constraints:**

- You MUST NOT select **Reabrir** because it reopens the cancelled item. If an unexpected active product or traveler is present, pause and record the discrepancy.
- You MUST record the intent to save in the checkpoint and submit **Salvar venda** once. If the expected closure prompt appears, verify the target and confirm **Ok**. Record the actual message or loss of response.
- You MUST NOT resubmit after an uncertain response because the cancellation may have persisted. Proceed with the read-only search in step 5.

### 5. Conferir o cartão no histórico

Run a fresh **Vendas → Buscar Venda** search with only **No. Venda** set to the supplied number. Read the matching card and report the outcome.

**Constraints:**

- You MUST mark completion only when one matching card shows the expected number, test title and **CANCELADA**. Report the sale number and status in `{pasta_execucao}/registro.md`.
- If the search fails or the card is missing, ambiguous or still active, You MUST report that the cancellation is unverified. Record the last observed state before any new decision.

## Examples

On 08/12/2026, sale 127, **TESTE HOSPEDAGEM**, had one lodging item, one traveler and no titles. The traveler became disabled and the item control changed to **Reabrir**. The save returned **Venda salva com sucesso.** A fresh search returned one grey card numbered 127 marked **CANCELADA**. A subsequent request for that same cancelled test ends at step 1.

## Troubleshooting

**The name remains visible after removal.** Read the status beside the traveler. **Contato desabilitado, reabilitar?** confirmed removal on sale 127.

**The supplier screen asks to save and close.** On the verified test the transition saved the sale before opening **Títulos do fornecedor**. The final card search is still required.

**The alert vanished.** Reconcile by sale number. A grey card without a readable status or a success notification without a matching card is insufficient evidence.
