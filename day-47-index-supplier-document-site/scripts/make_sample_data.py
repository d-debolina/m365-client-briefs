"""Create the fictional sample data for Day 47 INDEX (supplier document site).

Fictional company: Tailspin Packaging. Suppliers, people, stock numbers and prices are all invented.
Run: python scripts/make_sample_data.py
"""
import csv, json, pathlib, random
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
random.seed(47)


def write_csv(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------- Suppliers (the lookup list) ----------
cats = ["Resins", "Films", "Inks", "Adhesives", "Cores", "Labels"]
prefixes = ["Alder", "Birch", "Cobalt", "Dune", "Ember", "Fjord", "Granite", "Harbor", "Iris", "Juniper",
            "Kestrel", "Lumen", "Meridian", "Nimbus", "Orchid", "Pioneer", "Quartz", "Raven", "Summit", "Tundra",
            "Umber", "Vale", "Willow", "Xenon", "Yarrow", "Zephyr"]
suffixes = ["Polymers", "Films", "Coatings", "Materials", "Supply"]
suppliers = []
for i in range(52):
    name = f"{prefixes[i % 26]} {suffixes[i // 26 + (i % 3)]}"
    suppliers.append([f"SUP-{i + 1:03d}", name, cats[i % 6], "Active" if i % 13 else "Inactive",
                      random.choice(["buyer1@tailspin.example", "buyer2@tailspin.example"])])
write_csv("suppliers.csv", ["SupplierID", "SupplierName", "Category", "Status", "Buyer"], suppliers)

# ---------- Site columns ----------
columns = [
    # internal, display, type, required, applies_to, indexed, notes
    ("IdxSupplier", "Supplier", "Lookup(Suppliers.SupplierName)", "Yes", "Both", "Yes", "Lookup to the Suppliers list; also shows SupplierID"),
    ("IdxStockNumber", "Stock number", "Text", "No", "Both", "Yes", "Format ST-#####; ALL when the document covers a whole range"),
    ("IdxDocType", "Document type", "Choice", "Yes", "Both", "Yes", "Commercial: Price list, Price notice, Quotation, Contract, Correspondence. Technical: TDS, SDS, Certificate, Spec"),
    ("IdxEffectiveDate", "Effective date", "Date", "Yes", "Commercial", "Yes", "Date the price or terms start"),
    ("IdxExpiryDate", "Expiry date", "Date", "No", "Both", "Yes", "Blank = no expiry"),
    ("IdxPriceStatus", "Price status", "Choice", "Yes", "Commercial", "Yes", "Current, Superseded, Pending review"),
    ("IdxCurrency", "Currency", "Choice", "No", "Commercial", "No", "CAD, USD, EUR"),
    ("IdxReviewStatus", "Review status", "Choice", "Yes", "Both", "Yes", "Pending review, Approved, Rejected"),
    ("IdxRevision", "Revision", "Text", "No", "Technical", "No", "Supplier's revision, e.g. 3 or C"),
    ("IdxMaterialGrade", "Material grade", "Text", "No", "Technical", "No", "Free text from the data sheet"),
    ("IdxReceivedDate", "Received date", "Date", "No", "Both", "Yes", "When the email or file arrived"),
    ("IdxExternalId", "External ID", "Text", "No", "Both", "Yes", "Hidden in forms; filled later by the database integration"),
]
write_csv("site_columns.csv", ["InternalName", "DisplayName", "Type", "Required", "AppliesTo", "Indexed", "Notes"], columns)

content_types = {
    "group": "Tailspin Supplier Documents",
    "contentTypes": [
        {"name": "Supplier Commercial Document", "parent": "Document",
         "columns": [c[0] for c in columns if c[4] in ("Commercial", "Both")],
         "libraries": ["Supplier Pricing", "Supplier Correspondence"]},
        {"name": "Supplier Technical Document", "parent": "Document",
         "columns": [c[0] for c in columns if c[4] in ("Technical", "Both")],
         "libraries": ["Technical Data Sheets", "Supplier Correspondence"]},
    ],
}
(DATA / "content_types.json").write_text(json.dumps(content_types, indent=2), encoding="utf-8")

# ---------- Permissions: groups x libraries ----------
perms = [
    ("Supplier Pricing", "Pricing Approvers", "Edit"), ("Supplier Pricing", "Purchasing", "Read"),
    ("Supplier Pricing", "Site Owners", "Full Control"),
    ("Technical Data Sheets", "All Staff", "Read"), ("Technical Data Sheets", "Purchasing", "Edit"),
    ("Technical Data Sheets", "Quality", "Edit"), ("Technical Data Sheets", "Site Owners", "Full Control"),
    ("Supplier Correspondence", "Purchasing", "Edit"), ("Supplier Correspondence", "Pricing Approvers", "Read"),
    ("Supplier Correspondence", "Site Owners", "Full Control"),
    ("Suppliers (list)", "All Staff", "Read"), ("Suppliers (list)", "Purchasing", "Edit"),
    ("Suppliers (list)", "Site Owners", "Full Control"),
]
write_csv("permissions_matrix.csv", ["Library", "Group", "PermissionLevel"], perms)
users = [
    ("amira.p", "Pricing Approvers"), ("ben.k", "Purchasing"), ("chloe.q", "Quality"),
    ("dev.s", "All Staff"), ("erin.o", "Site Owners"),
]
write_csv("test_users.csv", ["User", "Group"], [[f"{u}@tailspin.example", g] for u, g in users])

# ---------- Pilot documents ----------
docs = []
today = date(2027, 1, 15)
n = 0
for s in suppliers[:12]:
    sid, sname = s[0], s[1]
    stock = f"ST-{random.randint(10000, 99999)}"
    # one superseded + one current price list, one pending price notice
    for status, eff, kind in [("Superseded", today - timedelta(days=200), "Price list"),
                              ("Current", today - timedelta(days=20), "Price list"),
                              ("Pending review", today + timedelta(days=30), "Price notice")]:
        n += 1
        code = "PRICE" if kind == "Price list" else "NOTICE"
        docs.append({"DocID": f"D{n:03d}", "Library": "Supplier Pricing", "ContentType": "Supplier Commercial Document",
                     "FileName": f"{sid}_{code}_{stock}_{eff.isoformat()}_v1.pdf", "SupplierID": sid, "Supplier": sname,
                     "StockNumber": stock, "DocType": kind, "EffectiveDate": eff.isoformat(),
                     "ExpiryDate": "", "PriceStatus": status,
                     "Currency": random.choice(["CAD", "USD"]),
                     "ReviewStatus": "Pending review" if status == "Pending review" else "Approved", "Revision": ""})
    n += 1
    docs.append({"DocID": f"D{n:03d}", "Library": "Technical Data Sheets", "ContentType": "Supplier Technical Document",
                 "FileName": f"{sid}_TDS_{stock}_{(today - timedelta(days=90)).isoformat()}_v3.pdf", "SupplierID": sid,
                 "Supplier": sname, "StockNumber": stock, "DocType": "TDS", "EffectiveDate": "",
                 "ExpiryDate": (today + timedelta(days=random.choice([20, 400]))).isoformat(),
                 "PriceStatus": "", "Currency": "", "ReviewStatus": "Approved", "Revision": "3"})
    n += 1
    docs.append({"DocID": f"D{n:03d}", "Library": "Supplier Correspondence", "ContentType": "Supplier Commercial Document",
                 "FileName": f"{sid}_CORR_ALL_{(today - timedelta(days=random.randint(1, 60))).isoformat()}_v1.msg",
                 "SupplierID": sid, "Supplier": sname, "StockNumber": "ALL", "DocType": "Correspondence",
                 "EffectiveDate": (today - timedelta(days=60)).isoformat(), "ExpiryDate": "", "PriceStatus": "Current",
                 "Currency": "", "ReviewStatus": "Approved", "Revision": ""})
# one badly named file the checker must catch
docs.append({**docs[0], "DocID": "D999", "FileName": "Price list FINAL (2).pdf"})
header = list(docs[0].keys())
write_csv("pilot_documents.csv", header, [[d[h] for h in header] for d in docs])

# ---------- Saved views (20) ----------
V = []
def view(lib, name, flt, group="", sort="IdxEffectiveDate desc", cols="Name;Supplier;IdxStockNumber;IdxDocType;IdxEffectiveDate"):
    V.append([lib, name, flt, group, sort, cols])

for lib in ["Supplier Pricing", "Technical Data Sheets", "Supplier Correspondence"]:
    view(lib, "All documents", "")
    view(lib, "By supplier", "", group="Supplier", sort="Supplier asc")
    view(lib, "By stock number", "", group="IdxStockNumber", sort="IdxStockNumber asc")
    view(lib, "Pending review", "IdxReviewStatus=Pending review")
view("Supplier Pricing", "Current pricing", "IdxPriceStatus=Current")
view("Supplier Pricing", "Superseded pricing", "IdxPriceStatus=Superseded")
view("Supplier Pricing", "Price notices – upcoming", "IdxDocType=Price notice")
view("Supplier Pricing", "Current pricing by supplier", "IdxPriceStatus=Current", group="Supplier")
view("Technical Data Sheets", "Expiring in 30 days", "IdxExpiryDate<=+30")
view("Technical Data Sheets", "Data sheets (TDS)", "IdxDocType=TDS")
view("Supplier Correspondence", "Received last 30 days", "IdxReceivedDate>=-30")
view("Supplier Correspondence", "Commercial only", "ContentType=Supplier Commercial Document")
write_csv("views.csv", ["Library", "ViewName", "Filter", "GroupBy", "Sort", "Columns"], V)

# ---------- Acceptance tests ----------
first = docs[1]  # a current price list
tests = [
    ("F01", "find", "Current price list for one stock number returns exactly one document",
     f"Library=Supplier Pricing;IdxStockNumber={first['StockNumber']};IdxPriceStatus=Current", "1"),
    ("F02", "find", "Every supplier in the pilot has exactly one current price list",
     "Library=Supplier Pricing;IdxPriceStatus=Current;IdxDocType=Price list;per=SupplierID", "1"),
    ("F03", "find", "Pending review queue shows all price notices", "Library=Supplier Pricing;IdxReviewStatus=Pending review", "12"),
    ("F04", "find", "All files follow the naming standard", "naming", "0 failures"),
    ("F05", "find", "Every document has the required columns for its content type", "required", "0 failures"),
    ("P01", "permission", "Pricing approver can open Supplier Pricing", "amira.p@tailspin.example|Supplier Pricing", "Edit"),
    ("P02", "permission", "Purchasing can read but not edit Supplier Pricing", "ben.k@tailspin.example|Supplier Pricing", "Read"),
    ("P03", "permission", "Quality can NOT see Supplier Pricing", "chloe.q@tailspin.example|Supplier Pricing", "None"),
    ("P04", "permission", "All Staff can NOT see Supplier Pricing", "dev.s@tailspin.example|Supplier Pricing", "None"),
    ("P05", "permission", "All Staff can read Technical Data Sheets", "dev.s@tailspin.example|Technical Data Sheets", "Read"),
    ("P06", "permission", "All Staff can NOT see Supplier Correspondence", "dev.s@tailspin.example|Supplier Correspondence", "None"),
]
write_csv("acceptance_tests.csv", ["TestID", "Type", "Description", "Input", "Expected"], tests)
print(f"ok: {len(suppliers)} suppliers, {len(columns)} site columns, {len(V)} views, {len(docs)} pilot docs, {len(tests)} tests")
