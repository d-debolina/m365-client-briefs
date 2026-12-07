# INDEX – naming standard and governance (one page each)

## Naming standard
`<SupplierID>_<TYPE>_<StockNumber or ALL>_<YYYY-MM-DD>_v<revision>.<ext>`

| Part | Rule | Example |
|---|---|---|
| SupplierID | From the Suppliers list, never typed freehand | `SUP-014` |
| TYPE | PRICE, NOTICE, QUOTE, CONTRACT, CORR, TDS, SDS, CERT, SPEC | `PRICE` |
| Stock number | `ST-#####`, or `ALL` if the document covers a range | `ST-20431` |
| Date | Effective date (commercial) or issue date (technical), ISO format | `2027-01-01` |
| Revision | Supplier's revision, or v1, v2… | `v1` |

✅ `SUP-014_PRICE_ST-20431_2027-01-01_v1.pdf`  ❌ `Price list FINAL (2).pdf`

The name helps people who browse; **the metadata is what search, views and the future database rely on.**
If name and metadata disagree, the metadata wins and the name gets fixed.

## Governance
- **Owners:** Purchasing lead (content), IT lead (structure and permissions). Two site owners minimum.
- **Structure changes** (new column, choice value, content type, library): request to IT, test in DEV, then apply. No ad-hoc columns in libraries.
- **Folders:** none in Supplier Pricing and Technical Data Sheets. Views do the grouping.
- **Pricing confidentiality:** Supplier Pricing has unique permissions (Pricing Approvers edit, Purchasing read). No sharing links to outside people. Owners review membership every quarter.
- **Review flow:** new commercial documents arrive as *Pending review*; a Pricing Approver sets *Approved* and the price status. Only one *Current* price list per supplier and stock number (the acceptance check tests this).
- **Retention:** superseded price lists are kept, not deleted (audit trail). Agree a retention label with the records owner before the archive phase.
- **External integration:** apps get access with `Sites.Selected` or `Lists.SelectedOperations.Selected` and a site/list permission, never `Sites.ReadWrite.All`. See `graph-readiness.md`.
