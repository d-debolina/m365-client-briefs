"""Creates a fictional public folder tree for Day 38 ATTIC (Contoso Capital, a fictional investment firm).

Writes data/public-folders.csv in the shape the inventory script exports:
FolderPath, FolderClass, ItemCount, SizeMB, MailEnabled, PrimarySmtp, HasSubfolders, LastModified,
UniqueUsers, CustomRoles, Purpose
"""
import csv, pathlib, random

random.seed(38)
HERE = pathlib.Path(__file__).resolve().parents[1]
(HERE / "data").mkdir(exist_ok=True)

rows = []

def add(path, cls, items, mb, mail=False, smtp="", sub=False, last="2026-11-20", users=5, custom=False, purpose=""):
    rows.append(dict(FolderPath=path, FolderClass=cls, ItemCount=items, SizeMB=mb, MailEnabled=mail,
                     PrimarySmtp=smtp, HasSubfolders=sub, LastModified=last, UniqueUsers=users,
                     CustomRoles=custom, Purpose=purpose))

# Intake addresses: must keep their exact SMTP address
add("\\Intake\\Info", "IPF.Note", 48210, 9100, True, "info@contoso-capital.example", False, "2026-11-30", 12, True, "intake")
add("\\Intake\\Due Diligence", "IPF.Note", 22114, 6400, True, "due-diligence@contoso-capital.example", True, "2026-11-29", 9, True, "intake")
for fund in ("Alpha", "Beta", "Gamma", "Delta"):
    add(f"\\Funds\\Fund {fund}\\Inbox", "IPF.Note", random.randint(3000, 15000), random.randint(800, 4200), True,
        f"fund-{fund.lower()}@contoso-capital.example", True, "2026-11-28", random.randint(4, 8), True, "intake")
# Finance calendar fed by an internal database
add("\\Finance\\Capital Calls Calendar", "IPF.Appointment", 1840, 120, False, "", False, "2026-11-30", 25, False, "calendar")
add("\\Operations\\Holidays", "IPF.Appointment", 310, 8, False, "", False, "2026-10-02", 60, False, "calendar")
# Client folder trees with partial access
for c in ("Fabrikam Holdings", "Northwind Partners", "Tailspin Ventures", "Adatum Family Office", "Litware Trust", "Woodgrove Estate"):
    add(f"\\Clients\\{c}", "IPF.Note", random.randint(2000, 9000), random.randint(400, 2600), False, "", True,
        "2026-11-2" + str(random.randint(0, 9)), random.randint(3, 6), True, "client")
    add(f"\\Clients\\{c}\\Restricted", "IPF.Note", random.randint(100, 900), random.randint(30, 300), False, "", False,
        "2026-11-1" + str(random.randint(0, 9)), 2, True, "client")
# Team discussion folders
for t in ("Investment Committee", "Compliance", "IT Notices", "Social Club"):
    add(f"\\Teams\\{t}", "IPF.Note", random.randint(500, 6000), random.randint(50, 900), False, "", False,
        "2026-11-15", random.randint(8, 40), False, "team")
# Contacts and tasks (Groups batch migration doesn't take these)
add("\\Shared Contacts\\Brokers", "IPF.Contact", 2400, 30, False, "", False, "2026-09-01", 30, False, "contacts")
add("\\Operations\\Office Tasks", "IPF.Task", 520, 6, False, "", False, "2025-05-12", 6, False, "tasks")
# Old, cold history
for y in range(2004, 2016, 2):
    add(f"\\Archive\\{y}-{y+1}", "IPF.Note", random.randint(10000, 40000), random.randint(3000, 12000), False, "", True,
        f"{y+2}-01-15", 3, False, "archive")

with open(HERE / "data" / "public-folders.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print(f"wrote {len(rows)} folders")
