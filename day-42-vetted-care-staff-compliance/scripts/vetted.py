"""VETTED compliance rules: the same logic the daily Power Automate flow applies.
For every active or onboarding employee and every requirement of their role, work out one status:
  Missing | Pending review | Expired | Expiring | Valid
Then decide if the person is cleared to work (no blocking requirement Missing / Expired / Pending review).
Usage: python scripts/vetted.py [--today YYYY-MM-DD]"""
import csv, pathlib, sys, datetime as dt
from collections import defaultdict
D = pathlib.Path(__file__).resolve().parents[1] / "data"

def read(name):
    with open(D / name) as f: return list(csv.DictReader(f))

def status_for(req, doc, today):
    if doc is None: return "Missing"
    if doc["verification"] != "Verified": return "Pending review"
    if not doc["expiry"]: return "Valid"
    exp = dt.date.fromisoformat(doc["expiry"])
    if exp < today: return "Expired"
    if (exp - today).days <= int(req["remind_days"] or 0): return "Expiring"
    return "Valid"

def latest(docs):
    """Newest document of a type wins (a renewal replaces the old one, the old one stays as history)."""
    return max(docs, key=lambda d: d["issued"]) if docs else None

def evaluate(today):
    reqs, staff, docs = read("requirements.csv"), read("employees.csv"), read("documents.csv")
    by = defaultdict(list)
    for d in docs: by[(d["employee_id"], d["doc_type"])].append(d)
    rows = []
    for s in staff:
        if s["status"] not in ("Active", "Onboarding"): continue
        for r in [q for q in reqs if q["role"] == s["role"]]:
            doc = latest(by[(s["employee_id"], r["doc_type"])])
            rows.append(dict(employee_id=s["employee_id"], name=s["name"], role=s["role"], team=s["team"],
                             manager_email=s["manager_email"], doc_type=r["doc_type"], blocking=r["blocking"],
                             expiry=doc["expiry"] if doc else "", status=status_for(r, doc, today)))
    return rows

def clearance(rows):
    out = {}
    for r in rows:
        bad = r["blocking"] == "yes" and r["status"] in ("Missing", "Expired", "Pending review")
        out.setdefault(r["employee_id"], True)
        if bad: out[r["employee_id"]] = False
    return out

if __name__ == "__main__":
    today = dt.date(2027, 5, 17)
    if "--today" in sys.argv: today = dt.date.fromisoformat(sys.argv[sys.argv.index("--today") + 1])
    rows = evaluate(today); clr = clearance(rows)
    counts = defaultdict(int)
    for r in rows: counts[r["status"]] += 1
    print("As of", today, "·", dict(counts))
    print("Not cleared to work:", [k for k, v in clr.items() if not v])
    for r in rows:
        if r["status"] != "Valid":
            print(f"  {r['employee_id']} {r['name']:<18} {r['doc_type']:<24} {r['status']:<15} {r['expiry']}")
    with open(D / "compliance_snapshot.csv", "w", newline="") as f:
        c = csv.DictWriter(f, fieldnames=list(rows[0])); c.writeheader(); c.writerows(rows)
