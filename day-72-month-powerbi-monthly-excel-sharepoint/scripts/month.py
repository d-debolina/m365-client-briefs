"""MONTH: check the monthly folder and combine it the same way the Power Query does (teaching model, not Power BI).

  python scripts/month.py check     → which files will be used, which are skipped and why, header problems
  python scripts/month.py combine   → out/combined.csv + out/month-summary.md (totals and month-on-month change)
"""
import csv, pathlib, re, sys
from openpyxl import load_workbook

ROOT = pathlib.Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data" / "Monthly Sales"
OUT = ROOT / "out"
PATTERN = re.compile(r"^Sales_(\d{4})-(\d{2})\.xlsx$")
REQUIRED = ["Date", "Region", "Product", "Units", "Revenue"]
ALIASES = {"Sales Amount": "Revenue", "Amount": "Revenue", "Qty": "Units"}   # same list as the M code


def scan(folder=FOLDER):
    use, skip = [], []
    for p in sorted(folder.iterdir()):
        m = PATTERN.match(p.name)
        (use if m else skip).append((p, f"{m.group(1)}-{m.group(2)}" if m else "name doesn't match Sales_YYYY-MM.xlsx"))
    return use, skip


def read_table(path):
    wb = load_workbook(path, data_only=True)
    ws = wb["Data"]
    if "Sales" not in ws.tables:
        raise ValueError(f"{path.name}: no table called Sales")
    rows = list(ws[ws.tables["Sales"].ref])
    header = [ALIASES.get(c.value, c.value) for c in rows[0]]
    missing = [h for h in REQUIRED if h not in header]
    data = [dict(zip(header, [c.value for c in r])) for r in rows[1:]]
    return header, missing, data


def combine(use):
    out, problems = [], []
    for path, month in use:
        header, missing, data = read_table(path)
        if missing:
            problems.append(f"{path.name}: missing {missing}")
            continue
        extra = [h for h in header if h not in REQUIRED]
        if extra:
            problems.append(f"{path.name}: extra column(s) {extra} ignored")
        for r in data:
            out.append({"Month": month, **{h: r[h] for h in REQUIRED}})
    return out, problems


def summary(rows):
    by = {}
    for r in rows:
        by.setdefault(r["Month"], 0.0)
        by[r["Month"]] += float(r["Revenue"])
    months, lines, prev = sorted(by), [], None
    for m in months:
        change = "" if prev is None else f"{(by[m] - prev) / prev:+.1%}"
        lines.append((m, round(by[m], 2), change)); prev = by[m]
    return lines


def main(cmd):
    use, skip = scan()
    if cmd == "check":
        print("Will use:"); [print("  ", p.name, "→", m) for p, m in use]
        print("Skipped:"); [print("  ", p.name, "-", why) for p, why in skip]
        for p, _ in use:
            header, missing, _ = read_table(p)
            note = f"missing {missing}" if missing else "ok"
            print(f"   {p.name}: {note} (columns after renaming: {header})")
    elif cmd == "combine":
        rows, problems = combine(use)
        OUT.mkdir(exist_ok=True)
        with open(OUT / "combined.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["Month"] + REQUIRED); w.writeheader()
            for r in rows:
                r = dict(r); r["Date"] = r["Date"].strftime("%Y-%m-%d") if hasattr(r["Date"], "strftime") else r["Date"]
                w.writerow(r)
        lines = ["# MONTH summary", "", f"{len(rows)} rows from {len(use)} files · {len(skip)} files skipped", "",
                 "| Month | Revenue | vs previous |", "|---|---|---|"]
        lines += [f"| {m} | {v:,.2f} | {c} |" for m, v, c in summary(rows)]
        lines += ["", "Notes:"] + [f"- {p}" for p in problems]
        (OUT / "month-summary.md").write_text("\n".join(lines) + "\n")
        print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
