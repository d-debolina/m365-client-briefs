"""Compare a tenant's current state with the ANCHOR target and write a gap report.

Usage: python scripts/anchor_gap_check.py [current_state.json]
Exit code 0 = no High gaps, 1 = at least one High gap (handy in a pipeline).
"""
import csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORDER = {"High": 0, "Medium": 1, "Low": 2}
AREAS = ["Align", "Network", "Control", "Harden", "Observe", "Record"]


def load_checks():
    with open(ROOT / "data" / "readiness_checks.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def passes(check, actual):
    target = check["target"]
    if actual is None:
        return False
    if target.startswith(">="):          # sizing checks are judged by subnet_size.py
        return actual not in ("none", "", None)
    if "," in target:                     # allowed list: actual must not add anything
        return set(actual.split(",")) <= set(target.split(","))
    return actual == target


def gaps(checks, current):
    out = [c | {"actual": current.get(c["id"])} for c in checks if not passes(c, current.get(c["id"]))]
    return sorted(out, key=lambda c: (ORDER[c["severity"]], AREAS.index(c["area"]), c["id"]))


def report(checks, found):
    lines = ["# ANCHOR gap report", "",
             f"{len(checks) - len(found)} of {len(checks)} controls in place. "
             f"{sum(g['severity'] == 'High' for g in found)} High and "
             f"{sum(g['severity'] == 'Medium' for g in found)} Medium gaps.", "",
             "| ID | Sev | Area | Control | Expected | Found | Where to fix |", "|---|---|---|---|---|---|---|"]
    for g in found:
        lines.append(f"| {g['id']} | {g['severity']} | {g['area']} | {g['control']} | `{g['target']}` | `{g['actual']}` | {g['how_to_check']} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "fabrikam_current_state.json"
    checks, current = load_checks(), json.loads(path.read_text())
    found = gaps(checks, current)
    md = report(checks, found)
    (ROOT / "docs" / "gap-report-fabrikam.md").write_text(md)
    print(md)
    sys.exit(1 if any(g["severity"] == "High" for g in found) else 0)
