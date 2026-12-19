# CRATE Dataverse schema (prefix `cr_`)

| Table | Key columns | Alternate key | Notes |
|---|---|---|---|
| Customer (`cr_customer`) | Customer code, Name, Email, Credit limit (Currency), Legacy ID (Whole Number) | `cr_customercode` | Logo becomes an Image column, uploaded separately |
| Product (`cr_product`) | SKU, Name, Unit price (Currency), Weight kg (Float, 5 dp), Stock (Whole Number), Barcode (Text) | `cr_sku` | Barcode as text so users can see it (BigInt isn't shown in the UI) |
| Order (`cr_order`) | Order no. (autonumber `ORD-{SEQNUM:6}`), Customer (lookup), Order date, Status (choice), Tags (choices), Total (rollup of lines) | `cr_orderno` | Seed above the last Access number in every environment |
| Order line (`cr_orderline`) | Line key, Order (lookup), Product (lookup), Qty, Unit price, Discount % | `cr_linekey` | Line amount as a formula column |
| Shipment (`cr_shipment`) | Tracking no., Order (lookup), Carrier, Shipped on | `cr_trackingno` | Created by the "on Shipped" flow |

Status choice: New, Picking, Shipped, Cancelled. Business rule: when Status is Shipped, lock Status (no way back to New).

Load file column headers such as `cr_customer@cr_customercode` mean "find the Customer by its alternate key". Map them in
the dataflow or import wizard to the lookup column.
