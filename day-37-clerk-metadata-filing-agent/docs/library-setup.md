# CLERK library setup

## Site
One team site, e.g. `Records` (fictional). Keep it a **site**, not a subsite: autofill columns don't work in subsites.

## Intake library (`Intake`)
| Column | Type | Notes |
|---|---|---|
| DocType | Choice | Invoice, Purchase order, Contract, NDA, Policy, Timesheet, Other |
| Vendor / Counterparty / Owner / Employee / Department / PolicyName | Single line of text | Person columns can't be autofilled, so owners are text first and resolved later |
| InvoiceNumber / PONumber | Single line of text | |
| InvoiceDate / ContractStart / ContractEnd / EffectiveDate / PeriodEnding | Date | |
| Amount | Currency | |
| IntakeStatus | Choice | New, Needs info, Needs review, Ready, Filed, Duplicate (default New) |
| MissingFields | Single line of text | written by the routing check |
| AssignedTo | Person | who the agent asks (the uploader by default) |
| AIConfidence | Number | from the prompt |

Keep autofill to **10 columns or fewer** per library and files under 65 pages (Microsoft's guidance).

## Destination libraries
`Finance-Invoices`, `Finance-PurchaseOrders`, `Legal-Contracts`, `HR-Policies`, `HR-Timesheets`.
Each has the same columns as a **site content type** so metadata survives the move.

## Routing rules list (`CLERK Routing`)
Import `data/routing-rules.csv` into a Microsoft List. Admins change the rules here, never in the flow.

## Flows
1. **Extract** (When a file is created in Intake): get file content → Run a prompt (`extraction-prompt.md`) →
   Update file properties. *Or* use autofill columns on the Intake library and skip this flow.
2. **Check & route** (When a file's properties change, IntakeStatus ≠ Filed): read the rule for DocType →
   compute missing columns → set IntakeStatus (logic in `scripts/route.py`).
3. **File** (IntakeStatus = Ready): SharePoint **Move file** to the destination library → set IntakeStatus = Filed →
   write a row to the `CLERK Log` list. Moving inside the same tenant keeps version history.
