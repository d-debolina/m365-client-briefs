"""PORCH rules model: calendar privacy, org chart, SOP reviews and a permission check.

python scripts/porch.py  ->  out/calendar.csv, out/org-chart.md, out/sop-reviews.csv, out/permission-check.md
"""
import csv, datetime as dt, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
D, OUT = ROOT / "data", ROOT / "out"
PUBLIC_LABEL = {"Time off": "Away", "Remote work": "Working remotely"}


def load(name):
    with open(D / name, newline="") as f:
        return list(csv.DictReader(f))


def calendar_entry(req, people):
    """Only approved requests reach the company calendar, and never with the private reason."""
    if req["Status"] != "Approved":
        return None
    name = people[req["PersonId"]]["Name"]
    return {"Start": req["Start"], "End": req["End"], "Category": req["Type"],
            "Title": f"{name} – {PUBLIC_LABEL[req['Type']]}", "Source": req["RequestId"]}


def org_tree(staff):
    kids = {}
    for p in staff:
        kids.setdefault(p["ManagerId"], []).append(p)
    lines = []

    def walk(pid, depth):
        for p in sorted(kids.get(pid, []), key=lambda x: x["Name"]):
            lines.append("  " * depth + f"- **{p['Name']}**, {p['JobTitle']} ({p['Office']})")
            walk(p["Id"], depth + 1)
    walk("", 0)
    return "\n".join(lines)


def orphans(staff):
    ids = {p["Id"] for p in staff}
    return [p["Name"] for p in staff if p["ManagerId"] and p["ManagerId"] not in ids]


def add_months(d, m):
    y, mo = divmod(d.month - 1 + m, 12)
    return d.replace(year=d.year + y, month=mo + 1, day=min(d.day, 28))


def review_status(sop, today):
    due = add_months(dt.date.fromisoformat(sop["LastReviewed"]), int(sop["ReviewEveryMonths"]))
    if due < today:
        return due, "Overdue"
    if (due - today).days <= 30:
        return due, "Due soon"
    return due, "OK"


def permission_issues(matrix):
    """Flag the classic small-company mistakes: everyone editing, or sensitive areas readable by everyone."""
    issues = []
    for r in matrix:
        everyone = "everyone" in r["Group"].lower()
        if everyone and r["Level"] in ("Edit", "Full control"):
            issues.append(f"{r['Area']}: everyone can {r['Level'].lower()}")
        if "HR" in r["Area"] and everyone:
            issues.append(f"{r['Area']}: visible to everyone")
    return issues


def main(today=dt.date(2027, 1, 4)):
    OUT.mkdir(exist_ok=True)
    staff = load("staff.csv"); people = {p["Id"]: p for p in staff}
    cal = [e for e in (calendar_entry(r, people) for r in load("time-off-requests.csv")) if e]
    cal += [{"Start": e["Start"], "End": e["End"], "Category": e["Category"], "Title": e["Title"], "Source": "Company calendar"}
            for e in load("company-events.csv")]
    cal.sort(key=lambda e: e["Start"])
    with open(OUT / "calendar.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cal[0])); w.writeheader(); w.writerows(cal)
    (OUT / "org-chart.md").write_text("# Org chart (from Manager in Entra ID)\n\n" + org_tree(staff) + "\n")
    rows = []
    for s in load("sop-register.csv"):
        due, st = review_status(s, today)
        rows.append({"SopId": s["SopId"], "Title": s["Title"], "Owner": people[s["OwnerId"]]["Name"], "NextReview": due.isoformat(), "Status": st})
    with open(OUT / "sop-reviews.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    issues = permission_issues(load("permissions-matrix.csv"))
    (OUT / "permission-check.md").write_text("# Permission check\n\n" + ("\n".join(f"- {i}" for i in issues) or "No issues found.") + "\n")
    print(f"calendar: {len(cal)} entries · SOPs overdue: {sum(r['Status'] == 'Overdue' for r in rows)} · permission issues: {len(issues)}")


if __name__ == "__main__":
    main()
