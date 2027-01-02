"""Generate SIEVE sample data: reference lists, 12 fictional supplier invoices (PDF) and the extraction
results the AI Builder invoice model would return for them.

Run: python scripts/make_data.py   (needs reportlab)
Every supplier, number and address is invented.
"""
import csv, json, pathlib
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INV = DATA / "invoices"
INV.mkdir(parents=True, exist_ok=True)

SUPPLIERS = [
    ("SUP-001", "Fabrikam Office Supplies", "FB-TAX-1001", "EUR", "Active"),
    ("SUP-002", "Contoso Cleaning Services", "CT-TAX-2002", "EUR", "Active"),
    ("SUP-003", "Northwind Electrical", "NW-TAX-3003", "EUR", "Active"),
    ("SUP-004", "Tailspin Catering", "TS-TAX-4004", "EUR", "Active"),
    ("SUP-005", "Wingtip Print & Sign", "WT-TAX-5005", "USD", "Active"),
    ("SUP-006", "Adventure Works Furniture", "AW-TAX-6006", "EUR", "Blocked"),
]
POS = [
    ("PO-24001", "SUP-001", "EUR", 1240.00, "Open"),
    ("PO-24002", "SUP-002", "EUR", 3600.00, "Open"),
    ("PO-24003", "SUP-003", "EUR", 8750.00, "Open"),
    ("PO-24004", "SUP-004", "EUR", 980.00, "Closed"),
    ("PO-24005", "SUP-005", "USD", 2150.00, "Open"),
    ("PO-24006", "SUP-006", "EUR", 5400.00, "Open"),
    ("PO-24007", "SUP-001", "EUR", 415.50, "Open"),
]
TAX_RATES = [("STANDARD", 0.20), ("REDUCED", 0.10), ("ZERO", 0.0)]

# invoice_id, supplier name on invoice, tax id, PO, currency, net, tax rate, invoice no., confidence overrides, expected
INVOICES = [
    ("INV-01", "Fabrikam Office Supplies", "FB-TAX-1001", "PO-24001", "EUR", 1240.00, 0.20, "F-7781", {}, []),
    ("INV-02", "Contoso Cleaning Services", "CT-TAX-2002", "PO-24002", "EUR", 3600.00, 0.20, "CC-0912", {}, []),
    ("INV-03", "Northwind Electrical", "NW-TAX-3003", "PO-24003", "EUR", 9400.00, 0.20, "NW-5521", {}, ["AMOUNT_OVER_PO"]),
    ("INV-04", "Tailspin Catering", "TS-TAX-4004", "PO-24004", "EUR", 980.00, 0.10, "TC-118", {}, ["PO_CLOSED"]),
    ("INV-05", "Wingtip Print & Sign", "WT-TAX-5005", "PO-24005", "EUR", 2150.00, 0.20, "WP-44", {}, ["CURRENCY_MISMATCH"]),
    ("INV-06", "Adventure Works Furniture", "AW-TAX-6006", "PO-24006", "EUR", 5400.00, 0.20, "AWF-300", {}, ["SUPPLIER_BLOCKED"]),
    ("INV-07", "Litware Consulting", "LW-TAX-9999", "PO-24099", "EUR", 1500.00, 0.20, "LC-1", {}, ["SUPPLIER_UNKNOWN", "PO_NOT_FOUND"]),
    ("INV-08", "Fabrikam Office Supplies", "FB-TAX-1001", "PO-24001", "EUR", 1240.00, 0.20, "F-7781", {}, ["DUPLICATE_INVOICE"]),
    ("INV-09", "Fabrikam Office Supplies", "FB-TAX-1001", "PO-24007", "EUR", 415.50, 0.20, "F-7799", {"InvoiceTotal": 0.62}, ["LOW_CONFIDENCE"]),
    ("INV-10", "Contoso Cleaning Services", "CT-TAX-2002", "PO-24003", "EUR", 800.00, 0.20, "CC-0930", {}, ["PO_SUPPLIER_MISMATCH"]),
    ("INV-11", "Northwind Electrical", "NW-TAX-3003", "PO-24003", "EUR", 8790.00, 0.17, "NW-5530", {}, ["TAX_RATE_INVALID"]),
    ("INV-12", "Northwind Electrical", "NW-TAX-3003", "", "EUR", 320.00, 0.20, "NW-5540", {"PurchaseOrder": 0.0}, ["PO_MISSING"]),
]


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def pdf(inv):
    iid, name, tax_id, po, cur, net, rate, no, *_ = inv
    c = canvas.Canvas(str(INV / f"{iid}.pdf"), pagesize=A4)
    y = 800
    for line, size in [(name, 16), (f"Tax ID: {tax_id}", 10), ("1 Sample Street, Example City", 10), ("", 10),
                       ("INVOICE", 20), (f"Invoice number: {no}", 11), ("Invoice date: 2026-12-15", 11),
                       (f"Purchase order: {po or '-'}", 11), ("Bill to: Contoso Holdings, Accounts Payable", 11), ("", 11),
                       (f"Services and goods as per order   net {net:,.2f} {cur}", 11),
                       (f"Tax {rate:.0%}   {net * rate:,.2f} {cur}", 11),
                       (f"Amount due   {net * (1 + rate):,.2f} {cur}", 13), ("", 10),
                       ("FICTIONAL SAMPLE INVOICE FOR A DEMO. NOT A REAL DOCUMENT.", 9)]:
        c.setFont("Helvetica-Bold" if size >= 13 else "Helvetica", size); c.drawString(60, y, line); y -= size + 10
    c.save()


write("suppliers.csv", ["supplier_id", "supplier_name", "tax_id", "currency", "status"], SUPPLIERS)
write("purchase_orders.csv", ["po_number", "supplier_id", "currency", "po_total_net", "status"], POS)
write("tax_rates.csv", ["code", "rate"], TAX_RATES)

extracted, expected = [], {}
for inv in INVOICES:
    iid, name, tax_id, po, cur, net, rate, no, conf, exp = inv
    pdf(inv)
    fields = {"VendorName": name, "VendorTaxId": tax_id, "InvoiceId": no, "InvoiceDate": "2026-12-15",
              "PurchaseOrder": po, "CurrencyCode": cur, "SubTotal": net, "TotalTax": round(net * rate, 2),
              "InvoiceTotal": round(net * (1 + rate), 2)}
    extracted.append({"file": f"invoices/{iid}.pdf", "fields": fields,
                      "confidence": {k: conf.get(k, 0.95) for k in fields}})
    expected[iid] = exp
(DATA / "invoices-extracted.json").write_text(json.dumps(extracted, indent=2))
(DATA / "expected-exceptions.json").write_text(json.dumps(expected, indent=2))
(DATA / "rules.json").write_text(json.dumps({
    "amount_tolerance_pct": 2.0, "min_confidence": 0.8,
    "check_fields": ["VendorName", "InvoiceId", "PurchaseOrder", "InvoiceTotal", "CurrencyCode"]}, indent=2))
print(f"{len(INVOICES)} invoices, {len(SUPPLIERS)} suppliers, {len(POS)} POs written to {DATA}")
