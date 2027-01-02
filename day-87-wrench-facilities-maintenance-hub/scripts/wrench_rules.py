"""WRENCH business rules, as plain Python so you can test them before building the flows.

The same rules run in Power Automate in the real build. The keyword classifier here is the
offline baseline the AI prompt is tested against: if the prompt disagrees with it, a human looks.

Run: python scripts/wrench_rules.py   -> out/triage-report.md
"""
import csv, json, pathlib, re, datetime as dt

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"


def load_csv(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_rules():
    return json.loads((DATA / "rules.json").read_text())


def parse_qr(payload):
    """'WRENCH|S01|A-0003' -> {'site_id': 'S01', 'asset_id': 'A-0003'}; anything else -> None."""
    m = re.fullmatch(r"WRENCH\|(S\d{2})\|(A-\d{4})", (payload or "").strip())
    return {"site_id": m.group(1), "asset_id": m.group(2)} if m else None


def _tokens(text):
    return set(re.findall(r"[a-z]+", (text or "").lower()))


def classify(text, categories):
    """Keyword baseline. Returns (code, score). score 0 means 'Unclassified, needs a human'."""
    words = _tokens(text)
    best, best_score = "UNC", 0
    for c in categories:
        score = len(words & set(c["keywords"].split()))
        if score > best_score:
            best, best_score = c["code"], score
    return best, best_score


def similarity(a, b):
    ta, tb = _tokens(a), _tokens(b)
    return len(ta & tb) / len(ta | tb) if ta | tb else 0.0


def find_duplicates(requests, window_days=7, threshold=0.5):
    """Pairs (new, original) with the same asset, open original, within the window and similar text."""
    open_states = {"Submitted", "Pending approval", "Approved", "In progress", "On hold"}
    rows = sorted(requests, key=lambda r: r["created"])
    pairs = []
    for i, new in enumerate(rows):
        t_new = dt.datetime.fromisoformat(new["created"])
        for old in rows[:i]:
            if old["asset_id"] != new["asset_id"] or old["status"] not in open_states:
                continue
            if (t_new - dt.datetime.fromisoformat(old["created"])).days > window_days:
                continue
            if similarity(old["description"], new["description"]) >= threshold:
                pairs.append((new["request_id"], old["request_id"]))
                break
    return pairs


def route_approval(cost, category, rules):
    if category in rules["always_urgent_categories"]:
        return "Urgent: dispatch now, facilities manager informed"
    for tier in rules["approval_tiers"]:
        if tier["max_cost"] is None or float(cost) <= tier["max_cost"]:
            return tier["approver"]


def sla_due(created, category, categories):
    hours = next(int(c["sla_hours"]) for c in categories if c["code"] == category)
    return dt.datetime.fromisoformat(created) + dt.timedelta(hours=hours)


def budget_flags(budgets, ratio):
    return [b["site_id"] for b in budgets if float(b["committed"]) / float(b["annual_budget"]) >= ratio]


def main():
    cats, reqs, rules = load_csv("categories.csv"), load_csv("requests.csv"), load_rules()
    budgets = load_csv("budgets.csv")
    agree = 0
    lines = ["# WRENCH triage report (fictional data)", "",
             "| Request | Baseline category | True | Approval route | SLA due |", "|---|---|---|---|---|"]
    for r in reqs:
        code, _ = classify(r["description"], cats)
        agree += code == r["true_category"]
        due = sla_due(r["created"], r["true_category"], cats).isoformat(timespec="minutes")
        lines.append(f"| {r['request_id']} | {code} | {r['true_category']} | "
                     f"{route_approval(r['estimated_cost'], r['true_category'], rules)} | {due} |")
    dups = find_duplicates(reqs, rules["duplicate_window_days"], rules["duplicate_similarity"])
    lines += ["", f"Baseline agreement: {agree}/{len(reqs)}", "",
              "## Possible duplicates", *([f"- {a} looks like {b}" for a, b in dups] or ["- none"]), "",
              "## Sites at or above the budget warning ratio",
              *([f"- {s}" for s in budget_flags(budgets, rules["budget_warning_ratio"])] or ["- none"])]
    OUT.mkdir(exist_ok=True)
    (OUT / "triage-report.md").write_text("\n".join(lines) + "\n")
    print(f"agreement {agree}/{len(reqs)}, duplicates {dups}")


if __name__ == "__main__":
    main()
