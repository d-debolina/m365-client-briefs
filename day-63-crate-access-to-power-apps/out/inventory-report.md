# CRATE inventory report – FabrikamOrders.accdb (fictional)

**Catalogue:** 5 tables, 33 columns, 4 queries (2 non-select: qryCloseOldOrders, qryMonthlySales), 5 forms, 3 reports, 7 VBA/macro rules.

**Verdict:** NOT READY – 2 column types to fix, 3 blocking data issues, 2 warnings.

## Column types that need work
- `tblCustomers.CustomerID` (AutoNumber) → (not migrated as data) keep old ID in a Whole Number + alternate key – Use a Dataverse autonumber column for new numbers
- `tblCustomers.CustomerCode` (Short Text(10)) → Single line of text – Unique index doesn't become an alternate key – create the key yourself
- `tblCustomers.Logo` (OLE Object) → (not migrated) – OLE Object isn't migrated; save images as files and use an Image/File column
- `tblCustomers.Notes` (Long Text (Rich Text)) → (not migrated) – Rich Text isn't migrated; convert to plain Long Text first
- `tblProducts.ProductID` (AutoNumber) → (not migrated as data) keep old ID in a Whole Number + alternate key – Use a Dataverse autonumber column for new numbers
- `tblProducts.SKU` (Short Text(20)) → Single line of text – Unique index doesn't become an alternate key – create the key yourself
- `tblProducts.WeightKg` (Number (Double)) → Float – Max 5 decimals and ±100 bn; convert to Decimal first for up to 10 decimals
- `tblProducts.Barcode` (Large Number) → BigInt – BigInt can't be shown in the Power Apps UI; store as text if users need to see it
- `tblProducts.Datasheet` (Attachment) → File – One attachment per File column
- `tblOrders.OrderID` (AutoNumber) → (not migrated as data) keep old ID in a Whole Number + alternate key – Use a Dataverse autonumber column for new numbers
- `tblOrders.OrderNo` (Short Text(12)) → Single line of text – Unique index doesn't become an alternate key – create the key yourself
- `tblOrders.OrderTotal` (Calculated) → (last value only) – Arrives as a static value; rebuild as a formula or rollup column
- `tblOrders.Tags` (Multi-value lookup) → Choices – Needs a manual prep step; only single-column multi-value lookups are supported
- `tblOrderLines.LineID` (AutoNumber) → (not migrated as data) keep old ID in a Whole Number + alternate key – Use a Dataverse autonumber column for new numbers
- `tblOrderLines.DiscountPct` (Number (Double)) → Float – Max 5 decimals and ±100 bn; convert to Decimal first for up to 10 decimals
- `tblShipments.ShipmentID` (AutoNumber) → (not migrated as data) keep old ID in a Whole Number + alternate key – Use a Dataverse autonumber column for new numbers

## Data issues
- **block** customers: duplicate CustomerCode 'C0004' (2 rows) – alternate key would fail
- **block** order_lines: LineID 320 points to missing OrderID 999
- **warn** products: FS-1007 WeightKg 0.1234567 has 7 decimals – Float keeps 5
- **block** products: FS-1013 WeightKg 2.5e+11 is outside the Float range – row would stay in Access
- **warn** orders: ORD-000045 stored total 3030.76 ≠ lines 3013.26 – recalc, don't copy

## Where each rule goes
- Block save if customer's open order total + this order > CreditLimit → Power Fx on the order-entry custom page + a server-side check (business rule or plug-in) so other channels can't bypass it
- OrderNo = 'ORD-' & Format(DMax(OrderID)+1,'000000') → Dataverse autonumber column ORD-{SEQNUM:6}; seed it above the highest Access number in every environment
- Warn if Qty > StockOnHand → Power Fx warning on the custom page (Qty > stock)
- Set Status='Shipped', create tblShipments row, reduce StockOnHand → Cloud flow (or Dataverse function) triggered by Status = Shipped: create Shipment, reduce stock
- Print rptPackingSlip → Word template + 'Populate a Microsoft Word template' (premium) or a Power BI paginated report
- Run qryCloseOldOrders → Scheduled cloud flow: cancel New orders older than 90 days
- Shipped orders cannot go back to New → Dataverse business rule / status reason transitions

## Load files (alternate-key lookups)
- `out/load/cr_customer.csv`
- `out/load/cr_order.csv`
- `out/load/cr_orderline.csv`
- `out/load/cr_product.csv`
- `out/load/cr_shipment.csv`

## Reconcile after the load
- customers: 20
- products (loadable): 14
- orders: 120
- order lines (valid): 319
- shipments: 84
- order value from lines: 186362.68
- orders Cancelled: 5
- orders New: 18
- orders Picking: 13
- orders Shipped: 84
