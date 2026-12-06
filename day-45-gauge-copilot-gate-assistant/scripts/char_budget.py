"""Check prompt and instruction files against their character budgets.

Agent Builder instructions: 8,000 characters (Microsoft Learn, checked Dec 2026).
Scheduled prompts: no published limit found, so GAUGE keeps them short on purpose (budget 1,500)
and puts the stable rules in the agent instructions instead.

Run: python scripts/char_budget.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUDGETS = {
    "prompts/agent-instructions.md": 8000,
    "prompts/daily-brief.md": 1500,
    "prompts/weekly-gate.md": 1500,
}


def check():
    rows, ok = [], True
    for rel, limit in BUDGETS.items():
        n = len((ROOT / rel).read_text(encoding="utf-8"))
        status = "OK" if n <= limit else "TOO LONG"
        ok &= n <= limit
        rows.append((rel, n, limit, status))
    return rows, ok


if __name__ == "__main__":
    rows, ok = check()
    for rel, n, limit, status in rows:
        print(f"{rel:32} {n:6,} / {limit:,}  {status}")
    sys.exit(0 if ok else 1)
