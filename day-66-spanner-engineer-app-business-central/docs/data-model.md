# Dataverse tables

Prefix `spn_`. Every table that another system writes to has an **alternate key**, so Dataverse itself refuses duplicates.

| Table | Key columns | Alternate key | Owner |
|---|---|---|---|
| Service Line | Company, Order No, Line No, Customer, Service Item, Description, Status, `BC Modified` | Company + Order No + Line No | Business Central |
| Allocation | Service Line (lookup), Engineer (lookup), Start, End, Status | none (many per line is normal) | Dispatcher |
| Submission | Allocation (lookup), `Submission ID` (text), Hours, Signature (image), Submitted On, Posting Status, Posting Message | Submission ID | Engineer |
| Stock Usage | Submission (lookup), `Usage ID` (text), Item (lookup), Quantity | Usage ID | Engineer |
| Job Photo | Submission (lookup), `Photo ID` (text), Photo (image), Caption | Photo ID | Engineer |
| Item | Company, Item No, Description, Unit | Company + Item No | Business Central |

Notes
- Dataverse doesn't enforce uniqueness when a key column is empty. Make key columns required and reject blanks in the flow.
- Avoid `< > * % & : / \ #` in key values: update and upsert by key don't work with them.
- Business Central virtual tables look tempting, but **virtual tables don't work offline**. Engineers need real rows.
- `Posting Status`: Draft → Submitted → Posting → Posted, or Held (with a message a person can act on).

# Security roles

| Role | Service Line / Item | Allocation | Submission, Usage, Photo |
|---|---|---|---|
| Engineer | Read (organisation) | Read and write own | Create, read, write own; no delete |
| Dispatcher | Read (organisation) | Create, read, write, delete (business unit) | Read (business unit) |
| Integration (application user) | Create, read, write | Read | Read, write |
| Support | Read | Read | Read, write `Posting Status` through a small admin app |

Make the engineer the **owner** of the allocation, so "own" rows do the filtering for the app and the offline profile.
