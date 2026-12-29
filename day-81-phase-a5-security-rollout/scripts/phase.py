"""PHASE plan checker: reads data/, writes out/plan-check.md, out/wave-plan.csv, out/backup-estimate.md.

A teaching model for sequencing a Microsoft 365 A5/E5 security rollout, not a Microsoft tool.
Run from the day folder:  python scripts/phase.py
"""
import csv, json, math, pathlib

DAY = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = DAY / "data", DAY / "out"
BACKUP_PRICE_PER_GIB = 0.15  # USD per GiB per month, Microsoft 365 Backup list price (checked 29 Dec 2026)
ESSENTIAL_WEEKS, FULL_WEEKS = 6, 12


def load_plan(path=DATA / "plan.csv"):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["start_week"], r["weeks"] = int(r["start_week"]), int(r["weeks"])
        r["end_week"] = r["start_week"] + r["weeks"] - 1
        r["deps"] = [d for d in r["depends_on"].split(",") if d]
    return {r["id"]: r for r in rows}


def check_plan(plan):
    """Return a list of problems: unknown deps, a task starting before its dependency ends,
    essential tasks depending on non-essential ones, and tracks that overrun."""
    problems = []
    for t in plan.values():
        for d in t["deps"]:
            if d not in plan:
                problems.append(f"{t['id']}: unknown dependency {d}")
                continue
            if t["start_week"] <= plan[d]["end_week"]:
                problems.append(f"{t['id']} starts in week {t['start_week']} but {d} ends in week {plan[d]['end_week']}")
            if t["essential"] == "Y" and plan[d]["essential"] != "Y":
                problems.append(f"{t['id']} is essential but depends on non-essential {d}")
    ess_end = max(t["end_week"] for t in plan.values() if t["essential"] == "Y")
    full_end = max(t["end_week"] for t in plan.values())
    if ess_end > ESSENTIAL_WEEKS:
        problems.append(f"essential track ends in week {ess_end} (limit {ESSENTIAL_WEEKS})")
    if full_end > FULL_WEEKS:
        problems.append(f"full plan ends in week {full_end} (limit {FULL_WEEKS})")
    return problems, ess_end, full_end


def check_conditional_access(policies, break_glass="BreakGlass"):
    """Every policy must exclude the break-glass group and start in report-only."""
    problems = []
    for p in policies:
        if break_glass not in p.get("exclude", []):
            problems.append(f"{p['name']}: break-glass accounts not excluded")
        if p.get("state") != "enabledForReportingButNotEnforced":
            problems.append(f"{p['name']}: starts as '{p.get('state')}', expected report-only")
    return problems


def check_dlp(stages_doc, min_sim_days=7):
    """Each DLP policy must start in simulation for at least min_sim_days before any blocking stage."""
    problems = []
    for pol in stages_doc:
        first = pol["stages"][0]
        if first["mode"] != "simulation" or first["days"] < min_sim_days:
            problems.append(f"{pol['policy']}: needs {min_sim_days}+ days in simulation first")
    return problems


def wave_plan(devices, wave_size=150):
    """Pilot first, then Windows corporate zero-touch, Windows other, macOS ABM, macOS other.
    Personal devices are listed separately (app protection, not full enrolment)."""
    order = [
        ("Pilot", lambda d: d["pilot_group"] == "Yes" and d["ownership"] == "Corporate"),
        ("Windows zero-touch", lambda d: d["platform"] == "Windows" and d["registered_for_zero_touch"] == "Yes"),
        ("Windows other corporate", lambda d: d["platform"] == "Windows"),
        ("macOS ABM (ADE)", lambda d: d["platform"] == "macOS" and d["registered_for_zero_touch"] == "Yes"),
        ("macOS other corporate", lambda d: d["platform"] == "macOS"),
    ]
    left = [d for d in devices if d["ownership"] == "Corporate"]
    personal = [d for d in devices if d["ownership"] != "Corporate"]
    waves, n = [], 0
    for name, rule in order:
        group = [d for d in left if rule(d)]
        left = [d for d in left if not rule(d)]
        for i in range(0, len(group), wave_size):
            n += 1
            for d in group[i:i + wave_size]:
                waves.append({"wave": n, "track": name, **d})
    return waves, personal


def backup_cost(scope, critical_only=False, price=BACKUP_PRICE_PER_GIB):
    """Monthly cost = (live size + second-stage recycle / deleted items) x price per GiB."""
    gib = sum(float(r["size_gib"]) + float(r["second_stage_recycle_gib"])
              for r in scope if not critical_only or r["critical"] == "Yes")
    return round(gib, 1), round(gib * price, 2)


def main():
    OUT.mkdir(exist_ok=True)
    plan = load_plan()
    plan_problems, ess_end, full_end = check_plan(plan)
    ca_problems = check_conditional_access(json.loads((DATA / "conditional-access.json").read_text()))
    dlp_problems = check_dlp(json.loads((DATA / "dlp-stages.json").read_text()))
    with open(DATA / "devices.csv", newline="") as f:
        devices = list(csv.DictReader(f))
    waves, personal = wave_plan(devices)
    win10 = [d for d in devices if d["os_version"].startswith("Windows 10")]
    with open(DATA / "backup-scope.csv", newline="") as f:
        scope = list(csv.DictReader(f))
    all_gib, all_cost = backup_cost(scope)
    crit_gib, crit_cost = backup_cost(scope, critical_only=True)

    with open(OUT / "wave-plan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(waves[0]))
        w.writeheader(); w.writerows(waves)

    lines = ["# PHASE plan check", "",
             f"- Essential track ends in week **{ess_end}** (limit {ESSENTIAL_WEEKS}); full plan ends in week **{full_end}** (limit {FULL_WEEKS}).",
             f"- Corporate devices in waves: **{len(waves)}** across **{max(x['wave'] for x in waves)}** waves; personal devices for app protection only: **{len(personal)}**.",
             f"- Devices still on Windows 10: **{len(win10)}** (upgrade or replace before the compliance policy goes On).",
             "", "## Problems found"]
    problems = plan_problems + ca_problems + dlp_problems
    lines += [f"- {p}" for p in problems] or ["- None"]
    (OUT / "plan-check.md").write_text("\n".join(lines) + "\n")

    (OUT / "backup-estimate.md").write_text(
        "# Microsoft 365 Backup estimate (fictional scope)\n\n"
        f"- Everything in scope: {all_gib} GiB → about ${all_cost}/month\n"
        f"- Critical only: {crit_gib} GiB → about ${crit_cost}/month\n\n"
        f"Price used: ${BACKUP_PRICE_PER_GIB}/GiB/month (US list, checked 29 Dec 2026). Restores are free.\n")
    print(f"essential ends week {ess_end} · full ends week {full_end} · {len(problems)} problems · "
          f"{len(waves)} devices in waves · backup ${all_cost}/month (critical ${crit_cost})")


if __name__ == "__main__":
    main()
