"""CRATE – Catalogue, Rebuild, Apps, Transfer, Exit.

Offline pre-flight for moving an Access order database to Dataverse + Power Apps:
  1. Catalogue  - inventory tables, queries, forms, reports and VBA rules
  2. Rebuild    - map every Access column type to a Dataverse column type (with warnings)
                  and every VBA / macro rule to a Power Platform home
  3. Transfer   - data checks (duplicate keys, orphans, Float range/precision, stale totals)
                  and load files keyed on alternate keys
  4. Exit       - reconciliation figures to compare after the load

Standard library only. Run from the day folder:  python scripts/crate.py
Type rules follow Microsoft Learn "Access to Dataverse data type mapping" (checked 19 Dec 2026).
"""
import csv, json, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"

FLOAT_MAX = 100_000_000_000          # Dataverse Float range ±100,000,000,000
FLOAT_DECIMALS = 5                   # Float keeps at most 5 decimal places

# Access type -> (Dataverse type, severity, note)
TYPE_MAP = {
    "AutoNumber": ("(not migrated as data) keep old ID in a Whole Number + alternate key", "info",
                   "Use a Dataverse autonumber column for new numbers"),
    "Short Text": ("Single line of text", "ok", ""),
    "Long Text (Rich Text)": ("(not migrated)", "block", "Rich Text isn't migrated; convert to plain Long Text first"),
    "Long Text": ("Multiple lines of text", "ok", ""),
    "Currency": ("Currency", "ok", ""),
    "OLE Object": ("(not migrated)", "block", "OLE Object isn't migrated; save images as files and use an Image/File column"),
    "Number (Double)": ("Float", "warn", "Max 5 decimals and ±100 bn; convert to Decimal first for up to 10 decimals"),
    "Number (Single)": ("Float", "warn", "Max 5 decimals and ±100 bn"),
    "Number (Long Integer)": ("Whole Number", "ok", ""),
    "Number (Integer)": ("Whole Number", "ok", ""),
    "Large Number": ("BigInt", "warn", "BigInt can't be shown in the Power Apps UI; store as text if users need to see it"),
    "Attachment": ("File", "warn", "One attachment per File column"),
    "Date/Time": ("Date and Time", "ok", ""),
    "Calculated": ("(last value only)", "warn", "Arrives as a static value; rebuild as a formula or rollup column"),
    "Multi-value lookup": ("Choices", "warn", "Needs a manual prep step; only single-column multi-value lookups are supported"),
}

# VBA / macro rule keyword -> where it lives in Power Platform
RULE_HOMES = [
    ("CreditLimit", "Power Fx on the order-entry custom page + a server-side check (business rule or plug-in) so other channels can't bypass it"),
    ("OrderNo", "Dataverse autonumber column ORD-{SEQNUM:6}; seed it above the highest Access number in every environment"),
    ("create tblShipments", "Cloud flow (or Dataverse function) triggered by Status = Shipped: create Shipment, reduce stock"),
    ("StockOnHand", "Power Fx warning on the custom page (Qty > stock)"),
    ("rptPackingSlip", "Word template + 'Populate a Microsoft Word template' (premium) or a Power BI paginated report"),
    ("qryCloseOldOrders", "Scheduled cloud flow: cancel New orders older than 90 days"),
    ("cannot go back", "Dataverse business rule / status reason transitions"),
]


def read_csv(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def base_type(access_type):
    if access_type.startswith("Short Text"):
        return "Short Text"
    return access_type


def catalogue(schema):
    t = schema["tables"]
    return {
        "tables": len(t), "columns": sum(len(c) for c in t.values()),
        "queries": len(schema["queries"]),
        "action_queries": [q["name"] for q in schema["queries"] if q["type"] != "select"],
        "forms": len(schema["forms"]), "reports": len(schema["reports"]), "vba_rules": len(schema["vba_rules"]),
    }


def map_types(schema):
    rows = []
    for table, cols in schema["tables"].items():
        for name, typ, extra in cols:
            dv, sev, note = TYPE_MAP.get(base_type(typ), ("?", "block", "Unknown type – check by hand"))
            if "unique index" in extra:
                note = (note + "; " if note else "") + "Unique index doesn't become an alternate key – create the key yourself"
                sev = "warn" if sev == "ok" else sev
            rows.append({"table": table, "column": name, "access_type": typ, "dataverse_type": dv,
                         "severity": sev, "note": note})
    return rows


def map_rules(schema):
    rows = []
    for r in schema["vba_rules"]:
        home = next((h for k, h in RULE_HOMES if k.lower() in r["rule"].lower() or k.lower() in r["where"].lower()),
                    "UNMAPPED – decide with the business")
        rows.append({"where": r["where"], "rule": r["rule"], "power_platform_home": home})
    return rows


def decimals(x):
    s = repr(float(x))
    return len(s.split(".")[1].rstrip("0")) if "." in s and "e" not in s else 0


def preflight(customers, products, orders, lines):
    issues = []
    for col, rows, label in [("CustomerCode", customers, "customers"), ("SKU", products, "products"),
                             ("OrderNo", orders, "orders")]:
        seen = collections.Counter(r[col] for r in rows)
        for k, v in seen.items():
            if v > 1:
                issues.append(("block", label, f"duplicate {col} '{k}' ({v} rows) – alternate key would fail"))
    order_ids = {r["OrderID"] for r in orders}
    prod_ids = {r["ProductID"] for r in products}
    for ln in lines:
        if ln["OrderID"] not in order_ids:
            issues.append(("block", "order_lines", f"LineID {ln['LineID']} points to missing OrderID {ln['OrderID']}"))
        if ln["ProductID"] not in prod_ids:
            issues.append(("block", "order_lines", f"LineID {ln['LineID']} points to missing ProductID {ln['ProductID']}"))
    for p in products:
        w = float(p["WeightKg"])
        if abs(w) > FLOAT_MAX:
            issues.append(("block", "products", f"{p['SKU']} WeightKg {w:g} is outside the Float range – row would stay in Access"))
        elif decimals(w) > FLOAT_DECIMALS:
            issues.append(("warn", "products", f"{p['SKU']} WeightKg {w} has {decimals(w)} decimals – Float keeps 5"))
    sums = collections.defaultdict(float)
    for ln in lines:
        sums[ln["OrderID"]] += int(ln["Qty"]) * float(ln["UnitPrice"]) * (1 - float(ln["DiscountPct"]) / 100)
    for o in orders:
        if abs(sums[o["OrderID"]] - float(o["OrderTotal"])) > 0.01:
            issues.append(("warn", "orders", f"{o['OrderNo']} stored total {o['OrderTotal']} ≠ lines {sums[o['OrderID']]:.2f} – recalc, don't copy"))
    return issues


def load_files(customers, products, orders, lines, shipments):
    """Write CSVs keyed on business keys so lookups resolve through alternate keys."""
    load = OUT / "load"
    load.mkdir(parents=True, exist_ok=True)
    cust_code = {c["CustomerID"]: c["CustomerCode"] for c in customers}
    sku = {p["ProductID"]: p["SKU"] for p in products}
    order_no = {o["OrderID"]: o["OrderNo"] for o in orders}

    def write(name, rows):
        with open(load / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

    write("cr_customer.csv", [{"cr_customercode": c["CustomerCode"], "cr_name": c["CompanyName"], "emailaddress": c["Email"],
                               "cr_creditlimit": c["CreditLimit"], "cr_legacyid": c["CustomerID"]} for c in customers])
    write("cr_product.csv", [{"cr_sku": p["SKU"], "cr_name": p["ProductName"], "cr_unitprice": p["UnitPrice"],
                              "cr_weightkg": round(float(p["WeightKg"]), FLOAT_DECIMALS), "cr_stock": p["StockOnHand"],
                              "cr_barcode_text": p["Barcode"]} for p in products if abs(float(p["WeightKg"])) <= FLOAT_MAX])
    write("cr_order.csv", [{"cr_orderno": o["OrderNo"], "cr_customer@cr_customercode": cust_code[o["CustomerID"]],
                            "cr_orderdate": o["OrderDate"], "cr_status": o["Status"], "cr_tags": o["Tags"].replace(";", ",")}
                           for o in orders])
    write("cr_orderline.csv", [{"cr_linekey": f"{order_no[l['OrderID']]}-{l['LineID']}", "cr_order@cr_orderno": order_no[l["OrderID"]],
                                "cr_product@cr_sku": sku[l["ProductID"]], "cr_qty": l["Qty"], "cr_unitprice": l["UnitPrice"],
                                "cr_discountpct": l["DiscountPct"]} for l in lines if l["OrderID"] in order_no])
    write("cr_shipment.csv", [{"cr_trackingno": s["TrackingNo"], "cr_order@cr_orderno": order_no[s["OrderID"]],
                               "cr_carrier": s["Carrier"], "cr_shippedon": s["ShippedOn"]} for s in shipments])
    return sorted(p.name for p in load.iterdir())


def reconciliation(customers, products, orders, lines, shipments):
    valid = [l for l in lines if l["OrderID"] in {o["OrderID"] for o in orders}]
    value = sum(int(l["Qty"]) * float(l["UnitPrice"]) * (1 - float(l["DiscountPct"]) / 100) for l in valid)
    by_status = collections.Counter(o["Status"] for o in orders)
    rows = [("customers", len(customers)), ("products (loadable)", sum(abs(float(p["WeightKg"])) <= FLOAT_MAX for p in products)),
            ("orders", len(orders)), ("order lines (valid)", len(valid)), ("shipments", len(shipments)),
            ("order value from lines", f"{value:.2f}")] + [(f"orders {k}", v) for k, v in sorted(by_status.items())]
    with open(OUT / "reconciliation.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["check", "expected_in_dataverse"]); w.writerows(rows)
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    schema = json.loads((DATA / "access_schema.json").read_text())
    customers, products = read_csv("customers.csv"), read_csv("products.csv")
    orders, lines, ships = read_csv("orders.csv"), read_csv("order_lines.csv"), read_csv("shipments.csv")

    cat = catalogue(schema)
    types = map_types(schema)
    rules = map_rules(schema)
    issues = preflight(customers, products, orders, lines)
    files = load_files(customers, products, orders, lines, ships)
    recon = reconciliation(customers, products, orders, lines, ships)

    for name, rows in [("type-mapping.csv", types), ("rule-mapping.csv", rules)]:
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

    blocks = [i for i in issues if i[0] == "block"]
    tblock = [t for t in types if t["severity"] == "block"]
    md = ["# CRATE inventory report – FabrikamOrders.accdb (fictional)", "",
          f"**Catalogue:** {cat['tables']} tables, {cat['columns']} columns, {cat['queries']} queries "
          f"({len(cat['action_queries'])} non-select: {', '.join(cat['action_queries'])}), {cat['forms']} forms, "
          f"{cat['reports']} reports, {cat['vba_rules']} VBA/macro rules.", "",
          f"**Verdict:** {'NOT READY' if blocks or tblock else 'READY'} – {len(tblock)} column types to fix, "
          f"{len(blocks)} blocking data issues, {len(issues) - len(blocks)} warnings.", "",
          "## Column types that need work"]
    md += [f"- `{t['table']}.{t['column']}` ({t['access_type']}) → {t['dataverse_type']} – {t['note']}"
           for t in types if t["severity"] != "ok"]
    md += ["", "## Data issues"] + [f"- **{s}** {where}: {msg}" for s, where, msg in issues]
    md += ["", "## Where each rule goes"] + [f"- {r['rule']} → {r['power_platform_home']}" for r in rules]
    md += ["", "## Load files (alternate-key lookups)"] + [f"- `out/load/{f}`" for f in files]
    md += ["", "## Reconcile after the load"] + [f"- {k}: {v}" for k, v in recon]
    (OUT / "inventory-report.md").write_text("\n".join(md) + "\n")

    print(f"Catalogue: {cat['tables']} tables, {cat['columns']} columns, {cat['vba_rules']} rules")
    print(f"Types: {len(tblock)} blocking, {sum(t['severity'] == 'warn' for t in types)} warnings")
    print(f"Data: {len(blocks)} blocking, {len(issues) - len(blocks)} warnings")
    print(f"Rules unmapped: {sum(r['power_platform_home'].startswith('UNMAPPED') for r in rules)}")
    print("Report: out/inventory-report.md")
    return cat, types, rules, issues, recon


if __name__ == "__main__":
    main()
