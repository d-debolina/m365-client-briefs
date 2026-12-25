"""SCRUB teaching model: the rules the three flows follow, in plain Python.

    python scripts/scrub.py      # import 1, import 2, then the change requests → out/
"""
import csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
ADMIN_FIELDS = ["Date", "Theatre", "StartTime", "Surgeon", "Procedure", "PatientRef", "Status"]
# Who may change what. Everything else goes through the admins.
EDITABLE = {"Surgeon": {"DurationMin", "SuggestedArrival"}, "Anesthesiologist": {"ConfirmedArrival"}}
COLS = ["CaseID", "Date", "Theatre", "StartTime", "Surgeon", "Procedure", "PatientRef", "DurationMin",
        "SuggestedArrival", "ConfirmedArrival", "Status", "Flag"]


def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def roles():
    return {r["Email"].lower(): r["Role"] for r in read("roster.csv")}


def sync(master, rows):
    """Apply one export of the admins' workbook to the master list. Returns permission/sync actions.

    - CaseID is the key: same ID = update, never a second item.
    - Only admin-owned columns are copied; durations and arrival times written by surgeons/anesthesia stay.
    - A surgeon change re-shares the item. Cancelled = status change, never a delete.
    - The same slot (date + theatre + start + patient) under a new CaseID is flagged, not created twice.
    """
    actions, seen = [], set()
    slots = {(m["Date"], m["Theatre"], m["StartTime"], m["PatientRef"]): cid for cid, m in master.items()}
    for r in rows:
        cid = r["CaseID"]
        if cid in seen:
            actions.append((cid, "skip", "same CaseID twice in this import"))
            continue
        seen.add(cid)
        slot = (r["Date"], r["Theatre"], r["StartTime"], r["PatientRef"])
        if cid not in master:
            if slot in slots and slots[slot] != cid:
                actions.append((cid, "flag", f"looks like {slots[slot]} (same slot and patient), not created"))
                continue
            master[cid] = {c: r.get(c, "") for c in COLS}
            master[cid]["Flag"] = ""
            slots[slot] = cid
            actions.append((cid, "create", f"grant Read to {r['Surgeon']} + Anesthesia group"))
            continue
        item = master[cid]
        changed = [f for f in ADMIN_FIELDS if item[f] != r[f]]
        if not changed:
            continue
        old_surgeon = item["Surgeon"]
        for f in changed:
            item[f] = r[f]
        if "Surgeon" in changed:
            actions.append((cid, "reassign", f"stop sharing, grant Read to {r['Surgeon']} (was {old_surgeon})"))
        if "Status" in changed and r["Status"] == "Cancelled":
            actions.append((cid, "cancel", "status Cancelled, item kept"))
        rest = [f for f in changed if f not in ("Surgeon", "Status")]
        if rest:
            actions.append((cid, "update", ", ".join(rest)))
    present = {r["CaseID"] for r in rows}
    for cid, item in master.items():
        if cid not in present and item["Status"] != "Cancelled":
            item["Flag"] = "not in latest import"
            actions.append((cid, "flag", "missing from latest import, check with admins"))
    return actions


def valid_time(v):
    parts = v.split(":")
    return len(parts) == 2 and all(p.isdigit() for p in parts) and 0 <= int(parts[0]) < 24 and 0 <= int(parts[1]) < 60


def apply_request(master, req, who):
    """Flow 2: one change request → written to the master or rejected with a reason."""
    item = master.get(req["CaseID"])
    by, field, value = req["RequestedBy"].lower(), req["Field"], req["NewValue"].strip()
    role = who.get(by)
    if not item:
        return "rejected", "unknown case"
    if item["Status"] == "Cancelled":
        return "rejected", "case is cancelled"
    if role == "Admin":
        pass
    elif role in EDITABLE:
        if field not in EDITABLE[role]:
            return "rejected", f"{role.lower()}s can't change {field}"
        if role == "Surgeon" and item["Surgeon"].lower() != by:
            return "rejected", "not your case"
    else:
        return "rejected", "not on the roster"
    if field == "DurationMin":
        if not value.isdigit() or not 15 <= int(value) <= 720:
            return "rejected", "duration must be 15–720 minutes"
    if field in ("SuggestedArrival", "ConfirmedArrival"):
        if not valid_time(value):
            return "rejected", "time must be HH:MM"
        if value >= item["StartTime"]:
            return "rejected", "arrival must be before the start time"
    item[field] = value
    return "applied", f"{field} = {value}"


def run():
    master, who = {}, roles()
    log = [("import 1", *a) for a in sync(master, read("master-import-1.csv"))]
    log += [("import 2", *a) for a in sync(master, read("master-import-2.csv"))]
    results = [(r["RequestID"], r["CaseID"], r["RequestedBy"], r["Field"], r["NewValue"],
                *apply_request(master, r, who)) for r in read("change-requests.csv")]
    return master, log, results


def write(master, log, results):
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    with (out / "master-after.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(master.values())
    with (out / "requests-result.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["RequestID", "CaseID", "RequestedBy", "Field", "NewValue", "Result", "Reason"])
        w.writerows(results)
    lines = ["# SCRUB sync log (fictional data)", "", "| Run | Case | Action | Detail |", "|---|---|---|---|"]
    lines += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in log if a == "import 2" or c != "create"]
    created = sum(1 for a, _, c, _ in log if a == "import 1" and c == "create")
    lines.insert(2, f"Import 1 created {created} cases and shared each one with its surgeon only.\n")
    (out / "sync-log.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    master, log, results = run()
    write(master, log, results)
    for row in log:
        if row[0] == "import 2":
            print(" · ".join(row))
    for r in results:
        print(f"{r[0]} {r[3]}={r[4]} by {r[2].split('@')[0]} → {r[5]} ({r[6]})")
