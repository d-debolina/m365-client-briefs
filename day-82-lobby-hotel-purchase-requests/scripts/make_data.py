"""Generate fictional sample data for Day 82 LOBBY. All names, suppliers and addresses are invented."""
import csv, json, random, pathlib

random.seed(82)
D = pathlib.Path(__file__).resolve().parents[1] / "data"
D.mkdir(exist_ok=True)

suppliers = [
    ("SUP-001", "Fabrikam Linen Services", "fabrikam-linen.example", "Housekeeping"),
    ("SUP-002", "Northwind Fresh Produce", "northwind-produce.example", "Kitchen"),
    ("SUP-003", "Tailspin Beverages", "tailspin-drinks.example", "Restaurant"),
    ("SUP-004", "Adatum Event Hire", "adatum-events.example", "Events"),
    ("SUP-005", "Proseware Cleaning Supplies", "proseware-clean.example", "Housekeeping"),
    ("SUP-006", "Litware Maintenance", "litware-maint.example", "Facilities"),
    ("SUP-007", "Wingtip Print & Signage", "wingtip-print.example", "Events"),
]
with open(D / "suppliers.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["SupplierId", "Name", "EmailDomain", "Department"]); w.writerows(suppliers)

approvers = [
    ("Housekeeping", "ana.housekeeping@contoso-hotel.example", "gm@contoso-hotel.example", 1500),
    ("Kitchen", "chef@contoso-hotel.example", "gm@contoso-hotel.example", 2500),
    ("Restaurant", "restaurant.manager@contoso-hotel.example", "gm@contoso-hotel.example", 2000),
    ("Events", "events.lead@contoso-hotel.example", "gm@contoso-hotel.example", 3000),
    ("Facilities", "facilities@contoso-hotel.example", "gm@contoso-hotel.example", 1000),
]
with open(D / "approvers.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Department", "Approver", "SecondApprover", "SecondApprovalAbove"]); w.writerows(approvers)

rows, n = [], 0
for i in range(30):
    sid, name, dom, dept = random.choice(suppliers)
    kind = random.choices(["pdf", "pdf", "pdf", "pdf", "noattach", "image", "unknown"], k=1)[0]
    n += 1
    msg = f"<msg-{1000+n}@mail.example>"
    sender = f"orders@{dom}" if kind != "unknown" else "sales@new-vendor.example"
    att = {"pdf": f"Order-{2700+n}.pdf", "noattach": "", "image": f"scan-{n}.jpg", "unknown": f"Quote-{n}.pdf"}[kind]
    amount = round(random.uniform(80, 4200), 2) if kind in ("pdf", "unknown") else ""
    rows.append([msg, f"2027-01-{4 + i // 6:02d}T{8 + i % 6}:15:00", sender, f"Purchase order {2700+n}", att, amount])
rows.append(rows[3][:])  # the same email delivered twice (duplicate guard)
with open(D / "incoming-emails.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["InternetMessageId", "Received", "From", "Subject", "Attachment", "AmountOnPdf"]); w.writerows(rows)

events = [
    ("2027-01-05", "Board breakfast – Fabrikam Partners", "Garden Room", "09:00", "11:00", "Mia Events", "555-0101", "08:30", "11:30"),
    ("2027-01-05", "Wedding tasting", "Restaurant", "14:00", "15:30", "Chef Leon", "555-0102", "13:30", "16:00"),
    ("2027-01-05", "Product launch – Tailspin Toys", "Ballroom", "18:00", "22:00", "Mia Events", "555-0101", "16:00", "23:00"),
    ("2027-01-06", "Team offsite – Northwind", "Library", "10:00", "16:00", "Jonas Front Office", "555-0103", "09:30", "16:30"),
]
with open(D / "events.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Date", "Event", "Room", "Start", "End", "InCharge", "Phone", "OnSiteFrom", "OnSiteTo"]); w.writerows(events)

# Illustrative reservation snapshot. NOT the reservation system's real API format: map your own export to this shape.
snap = {"date": "2027-01-05", "taken_at": "2027-01-05T16:00:00", "tables": [
    {"table": f"T{t:02d}", "seats": s, "booked": b} for t, (s, b) in enumerate(
        [(2, 1), (2, 0), (2, 1), (4, 1), (4, 1), (4, 0), (4, 1), (6, 1), (6, 0), (8, 1), (10, 0), (12, 1)], 1)]}
(D / "reservations-snapshot.json").write_text(json.dumps(snap, indent=2))
print("data written")
