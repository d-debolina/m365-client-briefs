# SIEVE build guide

## Dataverse tables (prefix `sv_`)
| Table | Columns | Filled from |
|---|---|---|
| `sv_supplier` | name, tax id (alternate key), currency, status (Active / Blocked) | `data/suppliers.csv` |
| `sv_purchaseorder` | PO number (alternate key), supplier (lookup), currency, net total, status (Open / Closed) | `data/purchase_orders.csv` |
| `sv_taxrate` | code, rate | `data/tax_rates.csv` |
| `sv_invoice` | file (file column), vendor name, vendor tax id, invoice no., date, PO number, currency, net, tax, total, lowest confidence, supplier (lookup), PO (lookup), status (Received / Ready to post / Exception / Approved / Rejected), exceptions (text), reviewer, review note | the flow |
| `sv_exception` | invoice (lookup), code (choice), message, resolved (yes/no) | the flow, one row per problem |

In a Dynamics 365 Finance environment you would read suppliers and POs through the finance and operations
virtual tables instead of copies. The checks don't change.

## Flow: SIEVE – Check invoice (automated cloud flow)
1. **Trigger:** *When a new email arrives (V3)* on the AP shared mailbox, only with attachments
   (or *When a file is created* in a SharePoint library for the demo).
2. **Apply to each attachment** where the name ends in `.pdf`.
3. **Extract information from invoices** (AI Builder prebuilt invoice model) with the file content.
4. **Add a new row** to `sv_invoice` with the extracted fields and the file.
5. **Lowest confidence:** `min()` over the confidences of the fields in `rules.json` → below 0.8 adds `LOW_CONFIDENCE`.
6. **List rows** `sv_supplier` filtered on tax id (fallback: name) → `SUPPLIER_UNKNOWN` / `SUPPLIER_BLOCKED`.
7. **List rows** `sv_invoice` with the same supplier and invoice number (excluding this row) → `DUPLICATE_INVOICE`.
8. **List rows** `sv_purchaseorder` on PO number → `PO_MISSING`, `PO_NOT_FOUND`, `PO_CLOSED`,
   `PO_SUPPLIER_MISMATCH`, `CURRENCY_MISMATCH`, `AMOUNT_OVER_PO` (net above PO net + 2%).
9. **Tax check:** tax ÷ net must match a rate in `sv_taxrate` (±0.02) → `TAX_RATE_INVALID`.
10. Collect codes in an array variable. Empty → status *Ready to post*. Otherwise status *Exception*,
    one `sv_exception` row per code, and an adaptive card in the AP Teams channel with the PDF link and the
    reasons, with *Approve anyway* / *Reject* / *Fix and re-check* buttons.

`scripts/sieve_check.py` is the same logic in Python. Run it before you build the flow, and use
`data/expected-exceptions.json` as your test list for the flow too.

## Review app
A small model-driven app *SIEVE review* with an *Exceptions* view (status = Exception), the invoice form
showing the PDF (file column) next to the extracted fields, and the exception subgrid. The reviewer
corrects a field, sets *resolved*, and a second flow (*When a row is modified*, status = Fix and re-check)
runs steps 5–10 again.

## Optional: AI prompt for the reason text
The checks are deterministic on purpose. If you want friendlier wording in Teams, add a prompt (basic model)
that turns the list of codes and values into two plain sentences. It never decides the outcome.
