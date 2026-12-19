"""Generate fictional sample data for Day 63 CRATE (Fabrikam Supply's old Access order database).

Everything is made up. Run from the day folder:  python scripts/make_data.py
"""
import csv, json, random, pathlib, datetime as dt

random.seed(63)
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

# ---------------------------------------------------------------- schema export
# What you'd get from an Access "Database Documenter" pass, simplified to JSON.
schema = {
    "database": "FabrikamOrders.accdb",
    "size_mb": 612,
    "tables": {
        "tblCustomers": [
            ["CustomerID", "AutoNumber", "pk"], ["CustomerCode", "Short Text(10)", "unique index"],
            ["CompanyName", "Short Text(120)", ""], ["Email", "Short Text(120)", ""],
            ["CreditLimit", "Currency", ""], ["Logo", "OLE Object", ""], ["Notes", "Long Text (Rich Text)", ""],
        ],
        "tblProducts": [
            ["ProductID", "AutoNumber", "pk"], ["SKU", "Short Text(20)", "unique index"],
            ["ProductName", "Short Text(120)", ""], ["UnitPrice", "Currency", ""],
            ["WeightKg", "Number (Double)", ""], ["StockOnHand", "Number (Long Integer)", ""],
            ["Barcode", "Large Number", ""], ["Datasheet", "Attachment", ""],
        ],
        "tblOrders": [
            ["OrderID", "AutoNumber", "pk"], ["OrderNo", "Short Text(12)", "unique index"],
            ["CustomerID", "Number (Long Integer)", "fk tblCustomers"], ["OrderDate", "Date/Time", ""],
            ["Status", "Short Text(20)", "lookup list: New;Picking;Shipped;Cancelled"],
            ["OrderTotal", "Calculated", "Sum of lines (stored)"], ["Tags", "Multi-value lookup", "Rush;Fragile;Export"],
        ],
        "tblOrderLines": [
            ["LineID", "AutoNumber", "pk"], ["OrderID", "Number (Long Integer)", "fk tblOrders"],
            ["ProductID", "Number (Long Integer)", "fk tblProducts"], ["Qty", "Number (Integer)", ""],
            ["UnitPrice", "Currency", ""], ["DiscountPct", "Number (Double)", ""],
        ],
        "tblShipments": [
            ["ShipmentID", "AutoNumber", "pk"], ["OrderID", "Number (Long Integer)", "fk tblOrders"],
            ["Carrier", "Short Text(40)", ""], ["TrackingNo", "Short Text(40)", ""], ["ShippedOn", "Date/Time", ""],
        ],
    },
    "queries": [
        {"name": "qryOpenOrders", "type": "select", "sql": "SELECT * FROM tblOrders WHERE Status IN ('New','Picking')"},
        {"name": "qryLowStock", "type": "select", "sql": "SELECT * FROM tblProducts WHERE StockOnHand < 20"},
        {"name": "qryCloseOldOrders", "type": "update", "sql": "UPDATE tblOrders SET Status='Cancelled' WHERE Status='New' AND OrderDate < Date()-90"},
        {"name": "qryMonthlySales", "type": "crosstab", "sql": "TRANSFORM Sum(OrderTotal) ..."},
    ],
    "forms": ["frmOrderEntry", "frmCustomer", "frmShippingQueue", "frmProducts", "frmSwitchboard"],
    "reports": ["rptPackingSlip", "rptInvoice", "rptMonthlySales"],
    "vba_rules": [
        {"where": "frmOrderEntry.BeforeUpdate", "rule": "Block save if customer's open order total + this order > CreditLimit"},
        {"where": "frmOrderEntry.OrderNo_DefaultValue", "rule": "OrderNo = 'ORD-' & Format(DMax(OrderID)+1,'000000')"},
        {"where": "frmOrderEntry.Qty_AfterUpdate", "rule": "Warn if Qty > StockOnHand"},
        {"where": "frmShippingQueue.cmdShip_Click", "rule": "Set Status='Shipped', create tblShipments row, reduce StockOnHand"},
        {"where": "frmShippingQueue.cmdShip_Click", "rule": "Print rptPackingSlip"},
        {"where": "mcrNightly (macro)", "rule": "Run qryCloseOldOrders"},
        {"where": "frmOrderEntry.Status_BeforeUpdate", "rule": "Shipped orders cannot go back to New"},
    ],
}
(DATA / "access_schema.json").write_text(json.dumps(schema, indent=2))

# ---------------------------------------------------------------- rows
names = ["Contoso Garden", "Northwind Traders", "Adatum Labs", "Tailspin Toys", "Woodgrove Retail", "Litware Tools",
         "Proseware Office", "Lucerne Print", "Alpine Ski House", "Coho Vineyard", "Wingtip Toys", "Relecloud Cafe",
         "Fourth Coffee", "Margie's Travel", "Trey Research", "Blue Yonder Air", "Humongous Ins", "Graphic Design Inst",
         "School of Fine Art", "VanArsdel Foods"]
customers = []
for i, nm in enumerate(names, 1):
    customers.append({"CustomerID": i, "CustomerCode": f"C{i:04d}", "CompanyName": nm,
                      "Email": f"orders@{nm.split()[0].lower().replace(chr(39), '')}.example",
                      "CreditLimit": random.choice([2000, 5000, 10000, 25000])})
customers[17]["CustomerCode"] = "C0004"   # duplicate code -> would break an alternate key
with open(DATA / "customers.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=customers[0].keys()); w.writeheader(); w.writerows(customers)

products = []
items = ["Hose reel", "Pruning shears", "Seed tray", "Planter 40cm", "Drip kit", "Glove pair", "Rake", "Watering can",
         "Soil 50L", "Bulb mix", "Trellis", "Fence clip", "Pond pump", "Solar lamp", "Bird feeder"]
for i, it in enumerate(items, 1):
    products.append({"ProductID": i, "SKU": f"FS-{1000+i}", "ProductName": it,
                     "UnitPrice": round(random.uniform(3, 180), 2), "WeightKg": round(random.uniform(0.1, 25), 3),
                     "StockOnHand": random.randint(0, 300), "Barcode": 5012345000000 + i})
products[6]["WeightKg"] = 0.1234567          # 7 decimals: Float keeps only 5
products[12]["WeightKg"] = 250000000000.0    # out of Float range: row stays in Access
with open(DATA / "products.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=products[0].keys()); w.writeheader(); w.writerows(products)

orders, lines, ships = [], [], []
start = dt.date(2026, 6, 1)
lid = 1
for oid in range(1, 121):
    d = start + dt.timedelta(days=random.randint(0, 190))
    status = random.choices(["New", "Picking", "Shipped", "Cancelled"], [15, 10, 70, 5])[0]
    cust = random.randint(1, 20)
    total = 0.0
    for _ in range(random.randint(1, 4)):
        p = random.choice(products)
        q = random.randint(1, 12)
        disc = random.choice([0, 0, 0, 5, 10])
        lines.append({"LineID": lid, "OrderID": oid, "ProductID": p["ProductID"], "Qty": q,
                      "UnitPrice": p["UnitPrice"], "DiscountPct": disc})
        total += q * p["UnitPrice"] * (1 - disc / 100)
        lid += 1
    orders.append({"OrderID": oid, "OrderNo": f"ORD-{oid:06d}", "CustomerID": cust, "OrderDate": d.isoformat(),
                   "Status": status, "OrderTotal": round(total, 2), "Tags": random.choice(["", "", "Rush", "Fragile;Export"])})
    if status == "Shipped":
        ships.append({"ShipmentID": len(ships) + 1, "OrderID": oid, "Carrier": random.choice(["Contoso Freight", "Fabrikam Post"]),
                      "TrackingNo": f"TRK{random.randint(10**8, 10**9-1)}", "ShippedOn": (d + dt.timedelta(days=2)).isoformat()})
orders[44]["OrderTotal"] = round(orders[44]["OrderTotal"] + 17.5, 2)   # stale stored total
lines.append({"LineID": lid, "OrderID": 999, "ProductID": 3, "Qty": 2, "UnitPrice": 9.99, "DiscountPct": 0})  # orphan line
for fn, rows in [("orders.csv", orders), ("order_lines.csv", lines), ("shipments.csv", ships)]:
    with open(DATA / fn, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print("data written:", len(customers), "customers,", len(products), "products,", len(orders), "orders,", len(lines), "lines")
