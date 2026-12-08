# Criar uma venda de hospedagem no PaxPro

## Overview

Create one new PaxPro sale with one lodging item and one traveler from a supplier confirmation. Use this procedure when the agency identifies the booking as a new sale. A completed save has an assigned sale number and a matching reopened item. Report the outcome in Brazilian Portuguese.

## Parameters

- **conta_paxpro** (required): Agency account identified by the operator and displayed in the signed-in PaxPro session.
- **confirmacao** (required): Supplier confirmation text or document supplied by the operator for this booking.
- **modo** (optional, default: rascunho): Use `rascunho` to prepare and review the form. Use `gravar` only when the operator authorizes saving this booking in this account.
- **pasta_execucao** (optional, default: private local case folder): Operator's private location for a minimal checkpoint. If omitted, use a folder under the user's local application data, keyed by a hash of the account and booking reference. Reuse the same folder on resume.

**Constraints for parameter acquisition:**

- If all required parameters are available, You MUST proceed to the steps.
- If required parameters are missing, You MUST ask for them together, using the exact parameter names.
- You MUST use an authenticated session for {conta_paxpro} and compare the account shown in the UI.
- You MUST keep checkpoints at `{pasta_execucao}/registro.md` outside shared repositories. Record the stage, candidate count, sale number, field names with issues, and reasons for decisions as needed.
- You MUST NOT copy credentials, the source document, or traveler details into the checkpoint because the original and the PaxPro record already hold that information.

## Steps

### 1. Procurar a reserva

Read {confirmacao} and take the supplier's booking reference from it. In the verified agency account, open **Vendas → Buscar Venda**. Before submitting, remove any other active restrictions, including **De** and **Até** if populated. Set **Reserva/Localizador** to the exact reference. Verify it is the only active criterion and select **Buscar Vendas** once.

**Constraints:**

- You MUST use visible cards to count matches. The message **Sem mais resultados** can appear for both an empty result and a successful match.
- You MUST use **Editar** on each plausible result card to inspect that existing sale and compare its booking reference, hotel, dates and traveler. This is a read-only check.
- On a single verified existing match, You MUST tell the operator in both modes that the stay is already registered and does not need a second entry. Identify it by the verified guest name, hotel and stay dates. Show the actual PaxPro sale number last as a secondary reference. Record the existing-sale outcome and end before opening a new form.
- For an uncertain match, You MUST identify the stay in everyday Brazilian Portuguese, show what the email says alongside what PaxPro shows for the differing field, and ask whether it is the same stay. Offer “É a mesma hospedagem”, “É outra hospedagem” and “Vou conferir depois”. With several candidates, show each stay by guest, hotel and dates, highlight the distinguishing detail if available, and offer “Nenhuma dessas” and “Vou conferir depois”. Use only sourced values.
- You MUST end creation when the operator confirms an existing stay. For a different stay, exclude the rejected candidate and check the remaining results before continuing. If the operator defers or the booking still cannot be identified, keep the run pending. You MUST NOT change an existing sale on the basis of this answer because identifying a booking does not authorize an edit.
- If the initial search completes successfully with zero result cards and there is no pending save, You MUST proceed directly to step 2. If the list fails to load or the result is uncertain, You MUST pause before creating a sale. An empty screen while loading is not a completed search.
- You MUST read any existing checkpoint before starting. If a save was previously attempted, reconcile it using step 6 before another creation.
- You MUST record the result and stage in `{pasta_execucao}/registro.md`.

### 2. Iniciar uma nova venda e escolher o produto

Select **Nova venda** on the **Vendas** dashboard to start a blank sale. Review **Data da venda** and **Consultor**. In **Selecione o item de venda**, choose **Diária de hospedagem** to show the hotel and traveler fields. This leaves the sale in draft until the authorized save in step 5.

**Constraints:**

- You MUST confirm that the new form shows the lodging fields and **Viajante**.
- You MUST distinguish creating a sale from adding an item inside an existing sale.
- You SHOULD note that the form is open in `{pasta_execucao}/registro.md`. The form is a draft until step 5 succeeds.

### 3. Preencher a hospedagem

Use the supplier document for **Fornecedor**, **Hotel (Fornecedor de Serviço)**, **Emissão**, **Reserva**, **Check-in**, **Check-out**, **Acomodação**, **Categoria** and **Regime**. Read **Diária(s)** from the form.

**Constraints:**

- You MUST select catalog matches and re-read the selected values. You MAY try a shorter search prefix if a full name returns no match.
- You MUST request missing required information or a choice between ambiguous records. Record unresolved field names in `{pasta_execucao}/registro.md` and stop before saving.
- You MUST independently check both dates against the confirmation and verify the number of nights. You MUST NOT infer checkout from check-in because PaxPro can copy the same date into both fields.
- You MUST leave optional hours and services unspecified unless supplied. Store the validated data in the draft form.

### 4. Revisar viajante e valores

Enter the traveler's **Nome** and **Sobrenome** under **Viajante**. Read back the reservation, dates, number of nights, catalog selections and totals.

**Constraints:**

- You MUST distinguish the traveler from **Responsável pela compra**. If the document identifies the buyer, compare the buyer to the displayed value. A mismatch goes to the operator for resolution.
- You MUST NOT treat an automatically displayed traveler as evidence of who paid because PaxPro used the traveler's name in the verified example.
- You MUST report any unresolved buyer identity to the reviewer without representing the proposed automatic buyer question as an approved product rule.
- You MUST route any real amounts that still require entry to the agency's financial procedure before saving. The verified zero-value example applies only to the test.
- You MUST record review status and unresolved field names in `{pasta_execucao}/registro.md`.

### 5. Salvar uma vez

In {modo} = `rascunho`, report the form ready for review and end. If the operator requests disposal, use **Voltar** and confirm the discard warning. In authorized `gravar` mode, select **Salvar venda**, read the closure warning and select **Ok**.

**Constraints:**

- You MUST confirm that review is complete and the authorization covers the current booking and account. A past test authorization applies only to that test.
- You MUST record save intent in `{pasta_execucao}/registro.md` immediately before submitting. On a resumed or concurrent run, use a single writer per booking and reconcile any pending attempt before proceeding.
- You MUST submit once and record the displayed outcome and assigned number in the checkpoint. You MUST NOT repeat a click after a timeout because the server may already have created the sale.
- If the response is uncertain, You MUST continue with a read-only search in step 6.

### 6. Reabrir e conferir

Return to **Vendas → Buscar Venda** after submission to verify persistence. Use **No. Venda** as the only active criterion if the assigned number is known. For an uncertain save with no number, use **Reserva/Localizador** as the only active criterion. Select **Buscar Vendas**, confirm the matching card and open **Editar**.

**Constraints:**

- You MUST compare supplier, hotel, issue date, booking, check-in, check-out, nights, accommodation, category, meal plan, first name and last name to the reviewed data. Separately report who appeared as **Responsável pela compra** if relevant.
- You MUST mark completion in `{pasta_execucao}/registro.md` only when the matching sale reopens and the 12 comparisons pass. Report its sale number. A mismatch is an exception, not a confirmed match.
- If there is no verified match after a save attempt, You MUST inspect the exact message and filters, and report an unresolved outcome until creation or rejection is established.
- You MUST NOT edit, cancel or recreate a record as part of this verification because each is a separate operation.

## Examples

The observed test in December 2026 used a fictitious traveler, dates 10–13 January 2027 and three nights. Searching the reference before saving returned zero cards. After saving, both the reference and the assigned number located sale 127. All 12 comparisons passed. This is a historical result.

## Troubleshooting

If selecting a hotel times out, search by a prefix and verify the full label before choosing. When a confirmation lacks checkout, request the missing date and leave the draft unsubmitted. If the receipt is missing, use the checkpoint and search before any retry.
