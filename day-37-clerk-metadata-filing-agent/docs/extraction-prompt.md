# CLERK extraction prompt (agent flow → Run a prompt, output = JSON)

Use this in the **Run a prompt** node of the agent flow (or as an AI prompt in a Power Automate cloud flow).
Input: `DocumentText` (from *Get file content* / text extraction). Output shape: **JSON** with the schema below.

## Instructions

You are a records clerk. Read the document text and return **only** JSON matching the schema.

Rules:
- `DocType` must be exactly one of: Invoice, Purchase order, Contract, NDA, Policy, Timesheet, Other.
- If a value is not clearly written in the document, return `null`. **Never guess.**
- Dates as `YYYY-MM-DD`. Amounts as numbers without currency symbols.
- `Confidence` is your own estimate (0–1) that `DocType` is right.

Document text:
{DocumentText}

## Output schema

```json
{
  "DocType": "Invoice",
  "Vendor": "string or null",
  "InvoiceNumber": "string or null",
  "InvoiceDate": "YYYY-MM-DD or null",
  "PONumber": "string or null",
  "Amount": 0,
  "Department": "string or null",
  "Counterparty": "string or null",
  "ContractStart": "YYYY-MM-DD or null",
  "ContractEnd": "YYYY-MM-DD or null",
  "Owner": "string or null",
  "PolicyName": "string or null",
  "EffectiveDate": "YYYY-MM-DD or null",
  "Employee": "string or null",
  "PeriodEnding": "YYYY-MM-DD or null",
  "Confidence": 0.0
}
```

Tip: anything below `Confidence` 0.7 is treated as **Needs review**, whatever the type says.
