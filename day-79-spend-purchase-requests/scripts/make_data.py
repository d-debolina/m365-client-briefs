"""Generate fictional sample data for Day 79 SPEND. Run: python scripts/make_data.py"""
import csv, random, datetime as dt, pathlib
random.seed(79)
D = pathlib.Path(__file__).resolve().parents[1] / "data"
D.mkdir(exist_ok=True)

depts = [  # Department, Manager (fictional), Monthly budget
    ("Operations", "megan.bowen@contoso.example", 6000),
    ("Marketing", "alex.wilber@contoso.example", 4000),
    ("IT", "diego.siciliani@contoso.example", 8000),
    ("HR", "lynne.robbins@contoso.example", 2500),
    ("Facilities", "isaiah.langer@contoso.example", 5000),
]
with open(D / "departments.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Department", "ManagerEmail", "MonthlyBudget"]); w.writerows(depts)

with open(D / "approval-settings.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Setting", "Value"])
    w.writerows([("FinanceApprover", "finance.team@contoso.example"),
                 ("FinanceThreshold", 0),        # 0 = every request goes to Finance after the manager (as briefed)
                 ("ReminderAfterHours", 48),
                 ("EscalateAfterHours", 96)])

requesters = ["adele.vance", "grady.archie", "henrietta.mueller", "johanna.lorenz", "lee.gu",
              "miriam.graham", "nestor.wilke", "patti.fernandez", "pradeep.gupta", "joni.sherman"]
items = [("Laptop docking station", 189), ("Ergonomic chair", 420), ("Conference speakerphone", 310),
         ("Trade show banner", 260), ("Software licence (annual)", 1200), ("Printer toner pack", 95),
         ("Safety boots", 140), ("Team training course", 1850), ("Monitor 27in", 280), ("Cleaning supplies", 75)]
statuses = ["Approved", "Approved", "Approved", "Rejected by manager", "Rejected by finance",
            "Pending manager", "Pending finance", "Draft"]
start = dt.datetime(2027, 1, 4, 9, 0)
rows = []
for i in range(1, 41):
    dept = random.choice(depts)[0]
    item, price = random.choice(items)
    qty = random.choice([1, 1, 1, 2, 3, 5])
    created = start + dt.timedelta(days=random.randint(0, 58), hours=random.randint(0, 7))
    st = random.choice(statuses)
    mgr_at = fin_at = ""
    if st not in ("Draft", "Pending manager"):
        mgr_at = (created + dt.timedelta(hours=random.randint(1, 60))).isoformat(timespec="minutes")
    if st in ("Approved", "Rejected by finance"):
        fin_at = (dt.datetime.fromisoformat(mgr_at) + dt.timedelta(hours=random.randint(1, 72))).isoformat(timespec="minutes")
    rows.append({"RequestID": f"PR-2027-{i:04d}", "Title": item, "Department": dept,
                 "Requester": f"{random.choice(requesters)}@contoso.example", "Quantity": qty,
                 "UnitPrice": price, "Total": qty * price, "Supplier": random.choice(["Fabrikam Supplies", "Northwind Office", "Tailspin Tech", "Litware Training"]),
                 "Status": st, "Created": created.isoformat(timespec="minutes"),
                 "ManagerDecisionAt": mgr_at, "FinanceDecisionAt": fin_at})
with open(D / "purchase-requests.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("wrote", len(rows), "requests")
