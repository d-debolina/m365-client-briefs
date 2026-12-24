"""Create the fictional monthly Excel files for Day 72 MONTH (run once; output is committed).

They stand in for a SharePoint document library folder "Monthly Sales" where someone drops one workbook a month.
Two realistic problems are built in: April renamed a column, May added one, and someone saved a copy.
"""
import pathlib, random, datetime as dt
from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = pathlib.Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "Monthly Sales"
FOLDER.mkdir(parents=True, exist_ok=True)
rnd = random.Random(72)
REGIONS = ["North", "South", "East", "West"]
PRODUCTS = {"Contoso Kettle": 39.0, "Contoso Toaster": 54.0, "Fabrikam Blender": 89.0, "Fabrikam Juicer": 120.0}


def month_rows(year, month):
    rows = []
    for day in (3, 10, 17, 24):
        for region in REGIONS:
            for product, price in PRODUCTS.items():
                units = max(0, int(rnd.gauss(40 + month * 3, 8)))
                rows.append([dt.date(year, month, day), region, product, units, round(units * price, 2)])
    return rows


def save(name, header, rows, extra=None):
    wb = Workbook(); ws = wb.active; ws.title = "Data"
    ws.append(header + ([extra] if extra else []))
    for r in rows:
        ws.append(r + (["" if rnd.random() > 0.2 else "promo week"] if extra else []))
    ref = f"A1:{chr(64 + len(header) + (1 if extra else 0))}{len(rows) + 1}"
    t = Table(displayName="Sales", ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)
    for c in ws["A"][1:]:
        c.number_format = "yyyy-mm-dd"
    wb.save(FOLDER / name)


H = ["Date", "Region", "Product", "Units", "Revenue"]
for m in range(1, 7):
    rows = month_rows(2027, m)
    if m == 4:
        save(f"Sales_2027-{m:02d}.xlsx", ["Date", "Region", "Product", "Units", "Sales Amount"], rows)  # renamed column
    elif m == 5:
        save(f"Sales_2027-{m:02d}.xlsx", H, rows, extra="Notes")                                      # extra column
    else:
        save(f"Sales_2027-{m:02d}.xlsx", H, rows)
    if m == 6:
        save("Sales_2027-06 - Copy.xlsx", H, rows)                                                     # a stray copy
(FOLDER / "How to add a month.txt").write_text("Save the new month as Sales_YYYY-MM.xlsx with a table called Sales.\n")
print(sorted(p.name for p in FOLDER.iterdir()))
