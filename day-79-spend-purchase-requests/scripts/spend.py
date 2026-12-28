"""SPEND teaching model: the approval routing, status rules and dashboard numbers, in plain Python.
The real build is Power Apps + SharePoint + Power Automate + Power BI; this file lets you test the rules first.
Run: python scripts/spend.py  ->  out/routing.csv and out/kpis.json
"""
import csv, json, pathlib, datetime as dt
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
STATUSES = ["Draft", "Pending manager", "Pending finance", "Approved", "Rejected by manager", "Rejected by finance", "Cancelled"]
# Allowed status changes. Anything else is refused (the flow, not the app, owns these columns).
TRANSITIONS = {
    "Draft": {"Pending manager", "Cancelled"},
    "Pending manager": {"Pending finance", "Rejected by manager", "Cancelled"},
    "Pending finance": {"Approved", "Rejected by finance"},
}

def load(name):
    with open(ROOT / "data" / name, newline="") as f:
        return list(csv.DictReader(f))

def settings():
    return {r["Setting"]: r["Value"] for r in load("approval-settings.csv")}

def route(req, depts, cfg):
    """Return the ordered approvers for one request, plus a note. Never lets anyone approve their own request."""
    mgr = {d["Department"]: d["ManagerEmail"] for d in depts}.get(req["Department"])
    fin = cfg["FinanceApprover"]
    steps, note = [], ""
    if not mgr:
        return [fin], "No manager on file for this department: sent to Finance and flagged"
    if mgr.lower() == req["Requester"].lower():
        note = "Requester is the department manager: manager step skipped, Finance decides"
    else:
        steps.append(mgr)
    if float(req["Total"]) >= float(cfg.get("FinanceThreshold", 0)):
        steps.append(fin)
    return steps, note

def can_move(old, new):
    return new in TRANSITIONS.get(old, set())

def hours(a, b):
    return (dt.datetime.fromisoformat(b) - dt.datetime.fromisoformat(a)).total_seconds() / 3600

def kpis(reqs):
    by_status = defaultdict(int); spend = defaultdict(float); cycle = []
    for r in reqs:
        by_status[r["Status"]] += 1
        if r["Status"] == "Approved":
            spend[r["Department"]] += float(r["Total"])
            cycle.append(hours(r["Created"], r["FinanceDecisionAt"]))
    return {"requests": len(reqs), "by_status": dict(sorted(by_status.items())),
            "approved_spend_by_department": {k: round(v, 2) for k, v in sorted(spend.items())},
            "avg_hours_to_full_approval": round(sum(cycle) / len(cycle), 1) if cycle else None}

def main():
    reqs, depts, cfg = load("purchase-requests.csv"), load("departments.csv"), settings()
    (ROOT / "out").mkdir(exist_ok=True)
    with open(ROOT / "out" / "routing.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["RequestID", "Approvers", "Note"])
        for r in reqs:
            s, n = route(r, depts, cfg); w.writerow([r["RequestID"], " > ".join(s), n])
    k = kpis(reqs)
    (ROOT / "out" / "kpis.json").write_text(json.dumps(k, indent=2))
    print(json.dumps(k, indent=2))

if __name__ == "__main__":
    main()
