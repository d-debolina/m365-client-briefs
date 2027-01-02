"""SIEVE checks: the same rules the Power Automate flow applies, as testable Python.

Input: what the invoice model extracted (data/invoices-extracted.json) plus the reference lists.
Output: out/results.csv and out/exceptions.md. An invoice with no exception is 'Ready to post'.

Run: python scripts/sieve_check.py
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"


def load_refs():
    def rows(name):
        with open(DATA / name, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    return {"suppliers": rows("suppliers.csv"), "pos": rows("purchase_orders.csv"),
            "tax_rates": [float(r["rate"]) for r in rows("tax_rates.csv")],
            "rules": json.loads((DATA / "rules.json").read_text())}


def check(inv, refs, seen):
    """Return a list of exception codes for one extracted invoice. `seen` holds (supplier_id, invoice no.)."""
    f, conf, rules = inv["fields"], inv["confidence"], refs["rules"]
    ex = []
    low = [k for k in rules["check_fields"] if conf.get(k, 0) < rules["min_confidence"] and f.get(k)]
    if low:
        ex.append("LOW_CONFIDENCE")
    sup = next((s for s in refs["suppliers"] if s["tax_id"] == f["VendorTaxId"]), None) or \
          next((s for s in refs["suppliers"] if s["supplier_name"].lower() == f["VendorName"].lower()), None)
    if not sup:
        ex.append("SUPPLIER_UNKNOWN")
    elif sup["status"] != "Active":
        ex.append("SUPPLIER_BLOCKED")
    if sup and (sup["supplier_id"], f["InvoiceId"]) in seen:
        ex.append("DUPLICATE_INVOICE")
    if sup:
        seen.add((sup["supplier_id"], f["InvoiceId"]))
    if not f.get("PurchaseOrder"):
        ex.append("PO_MISSING")
    else:
        po = next((p for p in refs["pos"] if p["po_number"] == f["PurchaseOrder"]), None)
        if not po:
            ex.append("PO_NOT_FOUND")
        else:
            if po["status"] != "Open":
                ex.append("PO_CLOSED")
            if sup and po["supplier_id"] != sup["supplier_id"]:
                ex.append("PO_SUPPLIER_MISMATCH")
            if f["CurrencyCode"] != po["currency"]:
                ex.append("CURRENCY_MISMATCH")
            limit = float(po["po_total_net"]) * (1 + rules["amount_tolerance_pct"] / 100)
            if float(f["SubTotal"]) > limit:
                ex.append("AMOUNT_OVER_PO")
    net, tax = float(f["SubTotal"]), float(f["TotalTax"])
    if net and not any(abs(tax - net * r) <= 0.02 for r in refs["tax_rates"]):
        ex.append("TAX_RATE_INVALID")
    return ex


def main():
    refs = load_refs()
    invoices = json.loads((DATA / "invoices-extracted.json").read_text())
    seen, results = set(), []
    for inv in invoices:
        iid = pathlib.Path(inv["file"]).stem
        results.append((iid, inv["fields"]["VendorName"], inv["fields"]["InvoiceTotal"], check(inv, refs, seen)))
    OUT.mkdir(exist_ok=True)
    with open(OUT / "results.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["invoice", "vendor", "total", "status", "exceptions"])
        for iid, v, t, ex in results:
            w.writerow([iid, v, t, "Exception" if ex else "Ready to post", ";".join(ex)])
    lines = ["# SIEVE exception report (fictional data)", ""]
    lines += [f"- **{iid}** {v} ({t}): " + (", ".join(ex) if ex else "ready to post") for iid, v, t, ex in results]
    (OUT / "exceptions.md").write_text("\n".join(lines) + "\n")
    print(f"{sum(1 for r in results if r[3])} of {len(results)} invoices sent to review")
    return results


if __name__ == "__main__":
    main()
