"""Fictional data for VETTED (Contoso Home Care, a made-up home care agency).
People, IDs, roles and dates are invented. No real employees, no real documents."""
import csv, pathlib, random, datetime as dt
D = pathlib.Path(__file__).resolve().parents[1] / "data"; D.mkdir(exist_ok=True)
random.seed(42)
AS_OF = dt.date(2027, 5, 17)   # the demo "today"; pass --today to vetted.py to change it

def w(name, rows):
    with open(D / name, "w", newline="") as f:
        c = csv.DictWriter(f, fieldnames=list(rows[0])); c.writeheader(); c.writerows(rows)

# What each role must hold. validity_months 0 = no expiry. blocking = can't be rostered without it.
REQ = [
  # role, doc_type, category, validity_months, remind_days, blocking
  ("Care worker", "Background check", "Vetting", 36, 90, "yes"),
  ("Care worker", "Right-to-work evidence", "Vetting", 0, 60, "yes"),
  ("Care worker", "Two references", "Vetting", 0, 0, "yes"),
  ("Care worker", "Signed contract", "Contract", 0, 0, "yes"),
  ("Care worker", "Moving and handling", "Training", 12, 30, "yes"),
  ("Care worker", "Safeguarding", "Training", 12, 30, "yes"),
  ("Care worker", "First aid", "Training", 36, 45, "no"),
  ("Care worker", "Infection control", "Training", 12, 30, "no"),
  ("Senior care worker", "Background check", "Vetting", 36, 90, "yes"),
  ("Senior care worker", "Right-to-work evidence", "Vetting", 0, 60, "yes"),
  ("Senior care worker", "Two references", "Vetting", 0, 0, "yes"),
  ("Senior care worker", "Signed contract", "Contract", 0, 0, "yes"),
  ("Senior care worker", "Moving and handling", "Training", 12, 30, "yes"),
  ("Senior care worker", "Safeguarding", "Training", 12, 30, "yes"),
  ("Senior care worker", "Medication competency", "Training", 12, 30, "yes"),
  ("Senior care worker", "First aid", "Training", 36, 45, "no"),
  ("Office staff", "Background check", "Vetting", 36, 90, "no"),
  ("Office staff", "Right-to-work evidence", "Vetting", 0, 60, "yes"),
  ("Office staff", "Signed contract", "Contract", 0, 0, "yes"),
  ("Office staff", "Data protection", "Training", 12, 30, "no"),
]
w("requirements.csv", [dict(role=r, doc_type=d, category=c, validity_months=v, remind_days=rd, blocking=b) for r, d, c, v, rd, b in REQ])

FIRST = ["Alex","Sam","Jordan","Priya","Tomas","Grace","Leon","Mei","Daniel","Amara","Ruth","Kofi","Elena","Hugo","Nadia","Owen","Zara","Ibrahim","Chloe","Marta"]
LAST  = ["Fernandes","Okafor","Novak","Patel","Lindqvist","Byrne","Moreau","Chen","Adeyemi","Kowalski","Silva","Mensah","Rossi","Dubois","Haddad","Price","Ahmed","Jensen","Walsh","Costa"]
roles = ["Care worker"]*13 + ["Senior care worker"]*4 + ["Office staff"]*3
staff = []
for i in range(20):
    start = AS_OF - dt.timedelta(days=random.randint(20, 1400))
    staff.append(dict(employee_id=f"EMP-{1001+i}", name=f"{FIRST[i]} {LAST[i]}", role=roles[i],
                      team=random.choice(["North","South","East"]) if roles[i]!="Office staff" else "Office",
                      manager_email=f"manager.{random.choice(['north','south','east'])}@contoso-care.example",
                      start_date=start.isoformat(), status="Active"))
staff[12]["status"] = "Onboarding"; staff[12]["start_date"] = (AS_OF + dt.timedelta(days=10)).isoformat()
w("employees.csv", staff)

def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return dt.date(d.year + y, mo + 1, min(d.day, 28))

docs, n = [], 1
for s in staff:
    for r in [q for q in REQ if q[0] == s["role"]]:
        _, dtype, cat, valid, _, _ = r
        roll = random.random()
        if s["status"] == "Onboarding" and dtype in ("Background check", "Two references"):
            continue                                   # new starter: still missing
        if roll < 0.025: continue                          # missing
        if valid:
            issued = AS_OF - dt.timedelta(days=random.randint(10, valid * 30 + 12))
            expiry = add_months(issued, valid).isoformat()
        else:
            issued = AS_OF - dt.timedelta(days=random.randint(10, 900)); expiry = ""
        if dtype == "Right-to-work evidence" and random.random() < 0.25:   # time-limited permission
            expiry = (AS_OF + dt.timedelta(days=random.choice([-5, 21, 45, 200, 400]))).isoformat()
        verified = "Pending review" if random.random() < 0.03 else "Verified"
        docs.append(dict(doc_id=f"DOC-{n:04d}", employee_id=s["employee_id"], doc_type=dtype, category=cat,
                         issued=issued.isoformat(), expiry=expiry, verification=verified,
                         file=f"Employee Files/{s['employee_id']}/{cat}/{s['employee_id']}_{dtype.replace(' ','-')}_{issued.isoformat()}.pdf"))
        n += 1
w("documents.csv", docs)
print(f"{len(staff)} employees, {len(docs)} documents, {len(REQ)} requirements (as of {AS_OF})")
