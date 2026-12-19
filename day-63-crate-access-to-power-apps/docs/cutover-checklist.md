# CRATE cut-over checklist (fictional Fabrikam Supply)

## Before the build
- [ ] Inventory signed off by the order desk: every form, report, query and VBA rule has a Power Platform home (`out/rule-mapping.csv`)
- [ ] Blocking column types fixed in a copy of the database (OLE Object → files, Rich Text → plain text)
- [ ] Duplicate business keys fixed (`C0004`), orphan lines removed or re-linked
- [ ] Float columns that need more than 5 decimals changed to Decimal first
- [ ] Alternate keys created: Customer code, SKU, Order no., Line key, Tracking no.

## Dry run (in a Test environment)
- [ ] Load `out/load/*.csv` in order: customers → products → orders → order lines → shipments
- [ ] Compare against `out/reconciliation.csv` (counts per table, order value, orders per status)
- [ ] Autonumber seed set above the highest Access order number (the seed doesn't travel with the solution)
- [ ] Order desk enters 10 real-looking orders end to end, including one over the credit limit
- [ ] Warehouse ships 5 orders; packing slips appear in SharePoint; stock goes down

## Cut-over weekend
- [ ] Freeze Access (make the file read-only for everyone)
- [ ] Final delta export and load; reconcile again
- [ ] Re-seed the autonumber in Production
- [ ] Turn on the nightly flow
- [ ] Keep the `.accdb` read-only for 90 days, then archive it

## After
- [ ] Every user has the licence the app needs (premium for model-driven apps and Dataverse)
- [ ] Remove the Access shortcuts from desktops
