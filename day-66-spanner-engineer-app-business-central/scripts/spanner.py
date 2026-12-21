"""SPANNER offline twin: the rules behind the Engineer App, tested without a tenant.

python scripts/spanner.py   -> writes out/run-report.md, out/bc-postings.csv, out/issues.csv
"""
import csv, json, pathlib
from collections import defaultdict
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"

def read(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))

# ---- S / N: sync without duplicates -------------------------------------------------
def line_key(row):
    """Business key = the Dataverse alternate key. A blank part means 'no key', never an insert."""
    parts = (row["company"].strip(), row["order_no"].strip(), str(row["line_no"]).strip())
    return parts if all(parts) else None

def sync_lines(incoming, existing):
    store = {line_key(r): dict(r) for r in existing}
    result = {"created": [], "updated": [], "unchanged": [], "rejected": []}
    for row in incoming:
        key = line_key(row)
        if key is None:
            result["rejected"].append(row)
        elif key not in store:
            store[key] = dict(row); result["created"].append(key)
        elif store[key] != row:
            store[key] = dict(row); result["updated"].append(key)
        else:
            result["unchanged"].append(key)
    return store, result

# ---- A: many allocations against one service order ----------------------------------
def overlaps(allocations):
    by_eng, found = defaultdict(list), []
    for a in allocations:
        by_eng[a["engineer"]].append((datetime.fromisoformat(a["start"]), datetime.fromisoformat(a["end"]), a["allocation_id"]))
    for eng, slots in by_eng.items():
        slots.sort()
        for i, one in enumerate(slots):
            for two in slots[i + 1:]:
                if two[0] < one[1]:
                    found.append((eng, one[2], two[2]))
    return found

def order_status(allocations, on_hold=()):
    """An order is ready to complete only when EVERY allocation is submitted and none is on hold."""
    by_order = defaultdict(list)
    for a in allocations:
        by_order[a["order_no"]].append("On hold" if a["allocation_id"] in on_hold else a["status"])
    return {o: ("Ready to complete" if all(s == "Submitted" for s in st) else f"{sum(s == 'Submitted' for s in st)} of {len(st)} submitted")
            for o, st in by_order.items()}

# ---- N: post each submission once ---------------------------------------------------
def plan_postings(submissions, allocations):
    known, seen = {a["allocation_id"]: a for a in allocations}, set()
    post, skipped, held = [], [], []
    for s in submissions:
        if s["submission_id"] in seen:
            skipped.append((s["submission_id"], "already handled"))
            continue
        seen.add(s["submission_id"])
        if s["allocation_id"] not in known:
            held.append((s["submission_id"], "allocation not found"))
        elif s["signature"] != "yes":
            held.append((s["submission_id"], "customer signature missing"))
        else:
            a = known[s["allocation_id"]]
            post.append({"submission_id": s["submission_id"], "order_no": a["order_no"], "line_no": a["line_no"],
                         "engineer": a["engineer"], "hours": s["hours"], "item_no": s["item_no"], "quantity": s["quantity"]})
    return post, skipped, held

# ---- R: reconcile the app with Business Central -------------------------------------
def reconcile(planned, posted):
    issues, by_id = [], defaultdict(list)
    for p in posted:
        by_id[p["submission_id"]].append(p)
    for p in planned:
        got = by_id.get(p["submission_id"], [])
        if not got:
            issues.append((p["submission_id"], "missing in Business Central"))
        elif len(got) > 1:
            issues.append((p["submission_id"], f"posted {len(got)} times"))
        elif (float(got[0]["hours"]), got[0]["item_no"], float(got[0]["quantity"])) != (float(p["hours"]), p["item_no"], float(p["quantity"])):
            issues.append((p["submission_id"], "hours or stock differ"))
    return issues

# ---- E / P: Test and Live really the same? ------------------------------------------
MUST_DIFFER = {"spn_BCEnvironment", "spn_SiteUrl"}
SERVICE_PREFIXES = ("svc-", "spn-")

def compare_environments(envs):
    test, live, issues = envs["test"], envs["live"], []
    for name, value in test["variables"].items():
        if name not in live["variables"]:
            issues.append(("High", f"variable {name} has no value in Live"))
        elif name in MUST_DIFFER and live["variables"][name] == value:
            issues.append(("High", f"variable {name} in Live still points to Test ({value})"))
    for name, owner in live["connections"].items():
        if not owner.startswith(SERVICE_PREFIXES):
            issues.append(("Medium", f"connection {name} in Live belongs to a person ({owner})"))
    for name, state in live["flows"].items():
        if state != "On":
            issues.append(("High", f"flow '{name}' is {state} in Live"))
    return issues

def main():
    OUT.mkdir(exist_ok=True)
    store, sync = sync_lines(read("bc_service_lines.csv"), read("dv_service_lines.csv"))
    alloc = read("allocations.csv")
    subs = read("submissions.csv")
    post, skipped, held = plan_postings(subs, alloc)
    held_ids = {i for i, _ in held}
    on_hold = {s["allocation_id"] for s in subs if s["submission_id"] in held_ids}
    rec = reconcile(post, read("bc_posted.csv"))
    env = compare_environments(json.loads((DATA / "environments.json").read_text()))
    clash, status = overlaps(alloc), order_status(alloc, on_hold)

    with open(OUT / "bc-postings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(post[0])); w.writeheader(); w.writerows(post)
    issues = [("Sync", "High", f"line without a full key: {r['customer']}") for r in sync["rejected"]]
    issues += [("Allocation", "Medium", f"{e}: {a} overlaps {b}") for e, a, b in clash]
    issues += [("Submission", "Medium", f"{i}: {why}") for i, why in held]
    issues += [("Reconcile", "High", f"{i}: {why}") for i, why in rec]
    issues += [("Environment", sev, text) for sev, text in env]
    with open(OUT / "issues.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["area", "severity", "issue"]); w.writerows(issues)

    lines = ["# SPANNER run report", "",
             f"- Service lines: {len(sync['created'])} created, {len(sync['updated'])} updated, {len(sync['unchanged'])} unchanged, {len(sync['rejected'])} rejected ({len(store)} rows in Dataverse)",
             f"- Submissions: {len(post)} to post, {len(skipped)} duplicate skipped, {len(held)} held",
             f"- Reconciliation: {len(rec)} differences", f"- Test vs Live: {len(env)} differences", "", "## Orders", ""]
    lines += [f"- {o}: {s}" for o, s in status.items()]
    lines += ["", "## Issues", ""] + [f"- **{sev}** · {area} · {text}" for area, sev, text in issues]
    (OUT / "run-report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
