# INDEX acceptance report (pilot set, as of 2027-01-15)

**10 of 11 tests passed.**

| Test | What | Expected | Got | Result |
|---|---|---|---|---|
| F01 | Current price list for one stock number returns exactly one document | 1 | 1 | ✅ |
| F02 | Every supplier in the pilot has exactly one current price list | 1 | 1 | ✅ |
| F03 | Pending review queue shows all price notices | 12 | 12 | ✅ |
| F04 | All files follow the naming standard | 0 failures | 1 failures (Price list FINAL (2).pdf) | ❌ |
| F05 | Every document has the required columns for its content type | 0 failures | 0 failures | ✅ |
| P01 | Pricing approver can open Supplier Pricing | Edit | Edit | ✅ |
| P02 | Purchasing can read but not edit Supplier Pricing | Read | Read | ✅ |
| P03 | Quality can NOT see Supplier Pricing | None | None | ✅ |
| P04 | All Staff can NOT see Supplier Pricing | None | None | ✅ |
| P05 | All Staff can read Technical Data Sheets | Read | Read | ✅ |
| P06 | All Staff can NOT see Supplier Correspondence | None | None | ✅ |

## Saved views (items in pilot set)

| Library | View | Filter | Group by | Items |
|---|---|---|---|---|
| Supplier Pricing | All documents | `—` | — | 37 |
| Supplier Pricing | By supplier | `—` | Supplier | 37 |
| Supplier Pricing | By stock number | `—` | IdxStockNumber | 37 |
| Supplier Pricing | Pending review | `IdxReviewStatus=Pending review` | — | 12 |
| Technical Data Sheets | All documents | `—` | — | 12 |
| Technical Data Sheets | By supplier | `—` | Supplier | 12 |
| Technical Data Sheets | By stock number | `—` | IdxStockNumber | 12 |
| Technical Data Sheets | Pending review | `IdxReviewStatus=Pending review` | — | 0 |
| Supplier Correspondence | All documents | `—` | — | 12 |
| Supplier Correspondence | By supplier | `—` | Supplier | 12 |
| Supplier Correspondence | By stock number | `—` | IdxStockNumber | 12 |
| Supplier Correspondence | Pending review | `IdxReviewStatus=Pending review` | — | 0 |
| Supplier Pricing | Current pricing | `IdxPriceStatus=Current` | — | 12 |
| Supplier Pricing | Superseded pricing | `IdxPriceStatus=Superseded` | — | 13 |
| Supplier Pricing | Price notices – upcoming | `IdxDocType=Price notice` | — | 12 |
| Supplier Pricing | Current pricing by supplier | `IdxPriceStatus=Current` | Supplier | 12 |
| Technical Data Sheets | Expiring in 30 days | `IdxExpiryDate<=+30` | — | 8 |
| Technical Data Sheets | Data sheets (TDS) | `IdxDocType=TDS` | — | 12 |
| Supplier Correspondence | Received last 30 days | `IdxReceivedDate>=-30` | — | n/a (column not in export) |
| Supplier Correspondence | Commercial only | `ContentType=Supplier Commercial Document` | — | 12 |
