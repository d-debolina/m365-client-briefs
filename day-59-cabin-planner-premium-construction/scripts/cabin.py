"""CABIN – offline twin of the Planner Premium construction set-up (Day 59).

It does what the plan's Timeline does (forward/backward pass, finish-to-start, working days, site-closed days)
so you can check the numbers, plus what the flows send.

Commands
  schedule              baseline dates + critical path -> out/schedule-<project>.csv
  delay                 apply data/delays.csv -> out/delay-impact.md (what moved, by how much)
  reminders --today D   overdue tasks, tasks due in 3 working days, decisions due in 5 days -> out/reminders-D.md
  weekly --today D      weekly status for the owner (external) and the team (internal) -> out/weekly-D.md
  all --today D

Standard library only. Fictional data (northwind-cottages.example).
"""
import csv, datetime as dt, pathlib, sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


CLOSED = {dt.date.fromisoformat(r["date"]) for r in read("calendar.csv")}


def is_work(d):
    return d.weekday() < 5 and d not in CLOSED


def next_work(d):
    while not is_work(d):
        d += dt.timedelta(days=1)
    return d


def add_work(d, n):
    """Date of the n-th working day after d (n >= 0; n=0 -> d itself if working)."""
    d = next_work(d)
    while n > 0:
        d += dt.timedelta(days=1)
        if is_work(d):
            n -= 1
    return d


def prev_work(d):
    d -= dt.timedelta(days=1)
    while not is_work(d):
        d -= dt.timedelta(days=1)
    return d


def work_days_between(a, b):
    """Working days from a to b (b > a -> positive)."""
    if a == b:
        return 0
    sign, lo, hi = (1, a, b) if b > a else (-1, b, a)
    n, d = 0, lo
    while d < hi:
        d += dt.timedelta(days=1)
        if is_work(d):
            n += 1
    return sign * n


def schedule(project, extra=None):
    """Forward + backward pass. extra = {task_id: extra working days}."""
    extra = extra or {}
    start = dt.date.fromisoformat(next(p["start"] for p in read("projects.csv") if p["project"] == project))
    tasks = [t for t in read("tasks.csv") if t["project"] == project]
    by_id = {t["id"]: t for t in tasks}
    dur = {t["id"]: int(t["duration_days"]) + int(extra.get(t["id"], 0)) for t in tasks}
    preds = {t["id"]: [p for p in t["predecessors"].split(";") if p] for t in tasks}
    es, ef = {}, {}
    for t in tasks:  # template is in dependency order
        i = t["id"]
        if preds[i]:
            latest = max(ef[p] for p in preds[i])
            s = latest if dur[i] == 0 else add_work(latest + dt.timedelta(days=1), 0)
        else:
            s = next_work(start)
        es[i] = s
        ef[i] = s if dur[i] == 0 else add_work(s, dur[i] - 1)
    finish = max(ef.values())
    succ = defaultdict(list)
    for i, ps in preds.items():
        for p in ps:
            succ[p].append(i)
    lf, ls = {}, {}
    for t in reversed(tasks):
        i = t["id"]
        if succ[i]:
            lf[i] = min(ls[s] if dur[s] == 0 else prev_work(ls[s]) for s in succ[i])
        else:
            lf[i] = finish
        ls[i] = lf[i] if dur[i] == 0 else _back(lf[i], dur[i] - 1)
    rows = []
    for t in tasks:
        i = t["id"]
        slack = work_days_between(ef[i], lf[i])
        rows.append({"id": i, "phase": t["phase"], "task": t["task"], "duration": dur[i],
                     "start": es[i], "finish": ef[i], "float": slack, "critical": slack == 0,
                     "milestone": t["milestone"] == "Y", "assignee_role": t["assignee_role"],
                     "predecessors": t["predecessors"]})
    return rows, finish


def _back(d, n):
    while n > 0:
        d -= dt.timedelta(days=1)
        if is_work(d):
            n -= 1
    return d


def projects():
    return [p["project"] for p in read("projects.csv")]


def write_schedule():
    OUT.mkdir(exist_ok=True)
    result = {}
    for p in projects():
        rows, finish = schedule(p)
        with open(OUT / f"schedule-{p.lower()}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "phase", "task", "duration_days", "start", "finish", "float_days", "critical", "milestone", "predecessors", "assignee_role"])
            for r in rows:
                w.writerow([r["id"], r["phase"], r["task"], r["duration"], r["start"], r["finish"], r["float"],
                            "Y" if r["critical"] else "", "Y" if r["milestone"] else "", r["predecessors"], r["assignee_role"]])
        result[p] = (rows, finish)
    return result


def delays_for(project):
    return {d["id"]: int(d["extra_days"]) for d in read("delays.csv") if d["project"] == project}


def delay_impact():
    lines = ["# Delay impact (what the Timeline will show after the PM enters the delays)", ""]
    impact = {}
    for p in projects():
        base, bfin = schedule(p)
        new, nfin = schedule(p, delays_for(p))
        slip = work_days_between(bfin, nfin)
        impact[p] = slip
        lines += [f"## {p}", "", f"Handover: {bfin} → **{nfin}** ({slip:+d} working days)", ""]
        for d in read("delays.csv"):
            if d["project"] == p:
                b = next(r for r in base if r["id"] == d["id"])
                lines.append(f'- {d["id"]} {b["task"]}: +{d["extra_days"]} days ({d["reason"]}). '
                             f'Float before: {b["float"]} days → ' + ("**on the critical path, pushes handover**" if b["float"] < int(d["extra_days"]) else "absorbed by float"))
        moved = [(b, n) for b, n in zip(base, new) if b["finish"] != n["finish"]]
        lines += ["", f"{len(moved)} tasks move. First five:", ""]
        lines += [f"- {b['id']} {b['task']}: {b['finish']} → {n['finish']}" for b, n in moved[:5]]
        lines.append("")
    (OUT / "delay-impact.md").write_text("\n".join(lines), encoding="utf-8")
    return impact


def current(project):
    rows, finish = schedule(project, delays_for(project))
    prog = {r["id"]: int(r["percent_complete"]) for r in read("progress.csv") if r["project"] == project}
    for r in rows:
        r["pct"] = prog.get(r["id"], 0)
    return rows, finish


def reminders(today):
    soon = add_work(today, 3)
    out = {"overdue": [], "due_soon": [], "decisions": []}
    for p in projects():
        rows, _ = current(p)
        for r in rows:
            if r["pct"] < 100 and r["finish"] < today and not r["milestone"]:
                out["overdue"].append((p, r))
            elif r["pct"] < 100 and today <= r["start"] <= soon:
                out["due_soon"].append((p, r))
    for d in read("decisions.csv"):
        if d["status"] == "Open" and dt.date.fromisoformat(d["needed_by"]) <= today + dt.timedelta(days=5):
            out["decisions"].append(d)
    L = [f"# Daily reminders – {today}", "", "## Overdue (team in Teams, trade by email)"]
    L += [f"- {p} {r['id']} {r['task']} – due {r['finish']}, {r['pct']}% – {r['assignee_role']}" for p, r in out["overdue"]] or ["- none"]
    L += ["", "## Starting in the next 3 working days"]
    L += [f"- {p} {r['id']} {r['task']} – starts {r['start']} – {r['assignee_role']}" for p, r in out["due_soon"]] or ["- none"]
    L += ["", "## Decisions needed (owner by email, PM in Teams)"]
    L += [f"- {d['id']} {d['project']}: {d['decision']} – needed by {d['needed_by']} – blocks {d['blocks_task']}" for d in out["decisions"]] or ["- none"]
    (OUT / f"reminders-{today}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return out


def weekly(today):
    L = [f"# Weekly status – week of {today}", ""]
    summary = {}
    for p in projects():
        base, bfin = schedule(p)
        rows, fin = current(p)
        work = [r for r in rows if r["assignee_role"] != "Supplier"]  # deliveries are waiting time, not work
        total = sum(r["duration"] for r in work) or 1
        done = sum(r["duration"] * r["pct"] / 100 for r in work)
        pct = round(100 * done / total)
        slip = work_days_between(bfin, fin)
        nxt = [r for r in rows if r["pct"] < 100 and r["start"] >= today][:3]
        decs = [d for d in read("decisions.csv") if d["project"] == p and d["status"] == "Open" and d["owner"].startswith("Owner")]
        summary[p] = {"pct": pct, "slip": slip, "handover": fin}
        L += [f"## {p} – {pct}% complete · handover {fin} ({'on plan' if slip == 0 else f'{slip:+d} working days vs plan'})", "",
              "**Coming up**", ""] + [f"- {r['task']} – starts {r['start']}" for r in nxt] + [
              "", "**Waiting on you (owner decisions)**", ""] + (
              [f"- {d['decision']} – by {d['needed_by']}" for d in decs] or ["- nothing this week"]) + [""]
    L += ["---", "Sent by the CABIN weekly flow. Reply to this email with questions; the schedule itself lives in Planner."]
    (OUT / f"weekly-{today}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return summary


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "all"
    today = dt.date.fromisoformat(argv[argv.index("--today") + 1]) if "--today" in argv else dt.date(2027, 6, 14)
    if cmd in ("schedule", "all"):
        for p, (rows, fin) in write_schedule().items():
            print(f"schedule {p}: {len(rows)} tasks, handover {fin}, critical {sum(r['critical'] for r in rows)}")
    if cmd in ("delay", "all"):
        print("delay:", delay_impact())
    if cmd in ("reminders", "all"):
        r = reminders(today)
        print(f"reminders {today}: {len(r['overdue'])} overdue, {len(r['due_soon'])} starting soon, {len(r['decisions'])} decisions")
    if cmd in ("weekly", "all"):
        print("weekly:", weekly(today))


if __name__ == "__main__":
    main(sys.argv)
