"""CHALK teaching model: the same steps the Fabric pipeline and notebook run, in plain Python.

1. Collect   – follow the API's nextLink pages (what the Copy activity's pagination rule does)
2. Harmonise – data quality checks; bad rows are quarantined with a reason, never silently dropped
3. Aggregate – build the star schema (dims + one fact) that the semantic model imports
4. Lock down – check row-level security per audience and small-number suppression for exports
5. Know      – write a DQ report the dashboard shows on its "Data health" page

Run: python scripts/chalk.py  ->  out/star/*.csv, out/quarantine.csv, out/dq-report.md, out/rls-check.md
"""
import csv, json, pathlib
from collections import Counter, defaultdict
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
LOAD_DATE = date(2027, 2, 26)      # the day the pipeline runs (fixed so tests are repeatable)
SUPPRESS_BELOW = 5                 # counts under 5 are shown as "<5" in funder exports
MAX_SESSION_HOURS = 4


def read(name):
    return list(csv.DictReader(open(DATA / name)))


def collect(first="page-1.json"):
    rows, page, pages = [], first, 0
    while page:
        body = json.loads((DATA / "api" / page).read_text())
        rows += body["value"]
        page, pages = body.get("nextLink"), pages + 1
    return rows, pages


def harmonise(rows, pupils, activities):
    clean, quarantine, seen = [], [], set()
    pupil_school = {p["PupilID"]: p["SchoolID"] for p in pupils}
    acts = {a["ActivityID"] for a in activities}
    for r in rows:
        reason = None
        if r["attendanceId"] in seen:
            reason = "duplicate attendanceId"
        elif r["pupilId"] not in pupil_school:
            reason = "unknown pupil"
        elif not r.get("activityId") or r["activityId"] not in acts:
            reason = "missing or unknown activity"
        elif pupil_school[r["pupilId"]] != r["schoolId"]:
            reason = "school doesn't match the pupil's school"
        elif not (0 < float(r["hours"]) <= MAX_SESSION_HOURS):
            reason = f"hours outside 0–{MAX_SESSION_HOURS}"
        elif date.fromisoformat(r["sessionDate"]) > LOAD_DATE:
            reason = "session date in the future"
        seen.add(r["attendanceId"])
        (quarantine if reason else clean).append({**r, "reason": reason} if reason else r)
    return clean, quarantine


def aggregate(clean, schools, pupils, activities):
    dim_date = sorted({r["sessionDate"] for r in clean})
    dims = {
        "dim_school": [{"SchoolKey": s["SchoolID"], "SchoolName": s["SchoolName"], "Area": s["Area"]} for s in schools],
        "dim_pupil": [{"PupilKey": p["PupilID"], "SchoolKey": p["SchoolID"], "YearGroup": p["YearGroup"],
                       "TargetGroup": p["TargetGroup"]} for p in pupils],
        "dim_activity": [{"ActivityKey": a["ActivityID"], "ActivityName": a["ActivityName"], "Category": a["Category"],
                          "PartnerKey": a["PartnerID"]} for a in activities],
        "dim_date": [{"DateKey": d.replace("-", ""), "Date": d, "Month": d[:7],
                      "Term": "Autumn" if d < "2027-01-01" else "Spring"} for d in dim_date],
    }
    fact = [{"AttendanceID": r["attendanceId"], "DateKey": r["sessionDate"].replace("-", ""), "PupilKey": r["pupilId"],
             "SchoolKey": r["schoolId"], "ActivityKey": r["activityId"], "Hours": float(r["hours"])} for r in clean]
    return dims, fact


def visible(fact, user, security, schools, activities):
    """Rows a user sees — mirrors the DAX roles in dax/rls-roles.dax."""
    rule = next((s for s in security if s["UserPrincipalName"] == user), None)
    if rule is None:
        return []                                   # not mapped = sees nothing
    area = {s["SchoolID"]: s["Area"] for s in schools}
    partner = {a["ActivityID"]: a["PartnerID"] for a in activities}
    a, scope = rule["Audience"], rule["Scope"]
    if a == "Programme":
        return fact
    if a == "Area":
        return [f for f in fact if area[f["SchoolKey"]] == scope]
    if a == "School":
        return [f for f in fact if f["SchoolKey"] == scope]
    if a == "Partner":
        return [f for f in fact if partner[f["ActivityKey"]] == scope]
    return []                                       # Funder: no row-level access, aggregate report only


def funder_export(fact, schools):
    """Participants per school and activity, with small numbers suppressed (no pupil-level rows leave)."""
    name = {s["SchoolID"]: s["SchoolName"] for s in schools}
    groups = defaultdict(set)
    for f in fact:
        groups[(name[f["SchoolKey"]], f["ActivityKey"])].add(f["PupilKey"])
    return [{"School": k[0], "Activity": k[1],
             "Participants": str(len(v)) if len(v) >= SUPPRESS_BELOW else f"<{SUPPRESS_BELOW}"}
            for k, v in sorted(groups.items())]


def run():
    schools, pupils, activities, security = read("schools.csv"), read("pupils.csv"), read("activities.csv"), read("security.csv")
    rows, pages = collect()
    clean, quarantine = harmonise(rows, pupils, activities)
    dims, fact = aggregate(clean, schools, pupils, activities)
    rls = {s["UserPrincipalName"]: len(visible(fact, s["UserPrincipalName"], security, schools, activities)) for s in security}
    return {"rows": rows, "pages": pages, "clean": clean, "quarantine": quarantine, "dims": dims, "fact": fact,
            "rls": rls, "funder": funder_export(fact, schools), "ctx": (schools, activities, security)}


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    r = run()
    for name, rows in r["dims"].items():
        write_csv(OUT / "star" / f"{name}.csv", rows)
    write_csv(OUT / "star" / "fact_participation.csv", r["fact"])
    write_csv(OUT / "quarantine.csv", r["quarantine"])
    write_csv(OUT / "funder-export.csv", r["funder"])
    reasons = Counter(q["reason"] for q in r["quarantine"])
    pupils_active = len({f["PupilKey"] for f in r["fact"]})
    hours = sum(f["Hours"] for f in r["fact"])
    dq = ["# CHALK data health (synthetic data)", "",
          f"- Pages read: {r['pages']} · rows received: {len(r['rows'])} · loaded: {len(r['clean'])} · quarantined: {len(r['quarantine'])}",
          f"- Participants: {pupils_active} · hours: {hours:g}", "", "## Quarantined rows by reason"]
    dq += [f"- {k}: {v}" for k, v in reasons.most_common()]
    (OUT / "dq-report.md").write_text("\n".join(dq) + "\n")
    rls = ["# Row-level security check", "", "| User | Rows visible |", "|---|---|"]
    rls += [f"| {u} | {n} |" for u, n in r["rls"].items()]
    (OUT / "rls-check.md").write_text("\n".join(rls) + "\n")
    print(f"pages {r['pages']}, loaded {len(r['clean'])}, quarantined {len(r['quarantine'])}: {dict(reasons)}")
