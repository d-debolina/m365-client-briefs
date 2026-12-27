"""Build a fictional tender package (Fabrikam Builders, 'Riverside Community Hub') as a ZIP.
It mixes what real tender ZIPs contain: PDFs, a Word scope, an Excel bill of quantities, sub-folders,
a nested ZIP of addenda and one PDF that is too long for a single prompt call (over 50 pages)."""
import io, zipfile, pathlib, csv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from docx import Document
from openpyxl import Workbook

D = pathlib.Path(__file__).resolve().parents[1] / "data"; D.mkdir(exist_ok=True)

def pdf(pages):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=A4)
    for lines in pages:
        y = 800
        for l in lines: c.drawString(50, y, l); y -= 18
        c.showPage()
    c.save(); return buf.getvalue()

itt = pdf([["INVITATION TO TENDER - Riverside Community Hub (fictional)", "Client: Fabrikam Builders (fictional)",
            "Tender closing date: 2027-03-12 14:00", "Contract form: lump sum. Liquidated damages: 1,500 per day.",
            "Retention: 5%. Site visit: 2027-02-24.", "Trades: concrete, structural steel, electrical, plumbing, roofing."]])
drawings = {f"Drawings/A-{n}.pdf": pdf([[f"Drawing A-{n} {t} (fictional)", f"Trades shown: {tr}"]])
            for n, t, tr in (("101", "Site plan", "concrete, landscaping"), ("201", "Elevations", "roofing, glazing"),
                             ("301", "Electrical layout", "electrical"))}
spec = pdf([[f"Specification Section 03 - Concrete (fictional) page {p}",
             "Concrete grade C32/40. Curing 7 days." if p == 1 else "Testing per batch.",
             "Hold point: engineer inspection before pour." if p == 37 else ""] for p in range(1, 61)])

doc = Document(); doc.add_heading("Scope of Works (fictional)", 1)
for t in ("Demolish existing shed and remove asbestos-free debris.", "Supply and install plumbing to amenities block.",
          "Roof: colorbond sheeting with 25-year warranty.", "Programme: 26 weeks from site possession."):
    doc.add_paragraph(t)
b = io.BytesIO(); doc.save(b); scope = b.getvalue()

wb = Workbook(); ws = wb.active; ws.title = "BoQ"
ws.append(["Item", "Trade", "Description", "Unit", "Qty"])
for r in [(1, "concrete", "Slab on ground 150mm", "m2", 640), (2, "structural steel", "Portal frames", "t", 18),
          (3, "electrical", "Switchboard and circuits", "item", 1), (4, "plumbing", "Amenities fit-out", "item", 1),
          (5, "roofing", "Roof sheeting", "m2", 720), (6, "glazing", "Shopfront glazing", "m2", 85)]:
    ws.append(r)
b = io.BytesIO(); wb.save(b); boq = b.getvalue()

add = io.BytesIO()
with zipfile.ZipFile(add, "w") as z:
    z.writestr("Addendum-01.pdf", pdf([["ADDENDUM 01 (fictional)", "Tender closing date moved to 2027-03-19 14:00.",
                                         "Add trade: glazing."]]))

with zipfile.ZipFile(D / "tender-RCH-2027-014.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("01-Invitation-to-Tender.pdf", itt)
    z.writestr("02-Scope-of-Works.docx", scope)
    z.writestr("03-Bill-of-Quantities.xlsx", boq)
    z.writestr("Drawings/", "")
    for p, data in drawings.items(): z.writestr(p, data)
    z.writestr("Specs/Spec-03-Concrete.pdf", spec)
    z.writestr("Addenda.zip", add.getvalue())

with open(D / "subcontractors.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["trade", "company", "contact"])
    for r in [("concrete", "Northwind Concrete", "quotes@northwind-concrete.example"),
              ("structural steel", "Tailspin Steel", "estimating@tailspin.example"),
              ("electrical", "Litware Electrical", "tenders@litware.example"),
              ("plumbing", "Proseware Plumbing", "office@proseware.example"),
              ("roofing", "Adatum Roofing", "rfq@adatum-roofing.example"),
              ("glazing", "Wingtip Glass", "sales@wingtip-glass.example")]:
        w.writerow(r)
print("ok")
