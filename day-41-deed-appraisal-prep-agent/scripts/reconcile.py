"""DEED reconcile step: turn candidate values from several sources into
accepted values (with evidence) or exceptions for a person. It never guesses.
Mirrors the rules the Power Automate flow applies. Usage: python scripts/reconcile.py"""
import csv, json, pathlib, re, datetime
D = pathlib.Path(__file__).resolve().parents[1] / "data"

def load():
    rules = {r["field"]: r for r in csv.DictReader(open(D / "field_rules.csv"))}
    cands = json.loads((D / "candidates.json").read_text())
    return rules, cands

def norm_text(v):
    return re.sub(r"[^a-z0-9 ]", "", str(v).lower().replace(",", " ")).split()

def valid(rule, v):
    t = rule["type"]
    try:
        if t == "date": datetime.date.fromisoformat(v)
        elif t in ("number", "int"): float(v)
        return True
    except (ValueError, TypeError):
        return False

def agree(rule, a, b):
    t, tol = rule["type"], rule["tolerance"]
    if t == "text": return norm_text(a) == norm_text(b)
    if t in ("number", "int"):
        a, b = float(a), float(b); tol = float(tol or 0)
        return abs(a - b) <= tol * max(abs(a), abs(b)) if t == "number" else abs(a - b) <= tol
    return str(a) == str(b)

def reconcile(rules, cands, min_conf=0.8):
    out = {}
    by = {}
    for c in cands: by.setdefault((c["assignment_id"], c["field"]), []).append(c)
    for a in sorted({c["assignment_id"] for c in cands}):
        for f, rule in rules.items():
            got = [c for c in by.get((a, f), []) if c["confidence"] >= min_conf and valid(rule, c["value"])]
            weak = [c for c in by.get((a, f), []) if c not in got]
            if not got:
                if rule["required"] == "yes":
                    why = "low confidence or invalid value" if weak else "missing in every source"
                    out[(a, f)] = {"status": "exception", "reason": why, "candidates": weak}
                continue
            first = got[0]
            if all(agree(rule, first["value"], c["value"]) for c in got[1:]):
                prio = rules[f]["sources"].split("|")
                best = sorted(got, key=lambda c: prio.index(c["source_id"]) if c["source_id"] in prio else 99)[0]
                out[(a, f)] = {"status": "accepted", "value": best["value"], "source_id": best["source_id"],
                               "evidence": [c["evidence"] for c in got]}
            else:
                out[(a, f)] = {"status": "exception", "reason": "sources disagree", "candidates": got}
    return out

if __name__ == "__main__":
    rules, cands = load(); res = reconcile(rules, cands)
    for (a, f), r in res.items():
        if r["status"] == "accepted":
            print(f"{a}  {f:<17} OK         {r['value']}  [{r['source_id']}, {len(r['evidence'])} evidence file(s)]")
        else:
            vals = ", ".join(f"{c['source_id']}={c['value']}" for c in r["candidates"]) or "-"
            print(f"{a}  {f:<17} EXCEPTION  {r['reason']}: {vals}")
    n = sum(1 for r in res.values() if r["status"] == "exception")
    print(f"\n{len(res)-n} accepted, {n} exceptions for a person to review")
