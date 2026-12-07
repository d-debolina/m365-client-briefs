"""INDEX acceptance check: run the findability and permission tests against the pilot set.

Works offline on the CSV exports in data/ (in a real site, export the library views to CSV first).
Writes docs/acceptance-report.md and exits 1 if any test fails, so you can rerun until it's clean.
Run: python scripts/check_acceptance.py
"""
import csv, json, pathlib, re, sys
from collections import Counter
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TODAY = date(2027, 1, 15)  # fixed "today" so the demo is repeatable

# Naming standard: <SupplierID>_<TYPE>_<StockNumber|ALL>_<YYYY-MM-DD>_v<rev>.<ext>
NAME_RE = re.compile(r"^SUP-\d{3}_(PRICE|NOTICE|QUOTE|CONTRACT|CORR|TDS|SDS|CERT|SPEC)_(ST-\d{5}|ALL)_\d{4}-\d{2}-\d{2}_v\w+\.(pdf|xlsx|docx|msg)$")
COL = {"IdxStockNumber": "StockNumber", "IdxPriceStatus": "PriceStatus", "IdxReviewStatus": "ReviewStatus",
       "IdxDocType": "DocType", "IdxExpiryDate": "ExpiryDate", "IdxEffectiveDate": "EffectiveDate",
       "IdxSupplier": "Supplier", "ContentType": "ContentType", "Library": "Library", "SupplierID": "SupplierID"}
RANK = {"None": 0, "Read": 1, "Edit": 2, "Full Control": 3}


def rows(name):
    with open(DATA / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def matches(doc, flt):
    """Filter syntax: 'Field=Value;Field<=+30' (days from today). Empty filter = everything."""
    for part in filter(None, flt.split(";")):
        m = re.match(r"(\w+)(<=|>=|=)(.*)", part)
        field, op, val = m.groups()
        key = COL.get(field)
        if key is None or key not in doc:
            return None  # column not in the export, can't evaluate offline
        have = doc[key]
        if op == "=":
            if have != val:
                return False
        else:
            if not have:
                return False
            limit = TODAY + timedelta(days=int(val))
            d = date.fromisoformat(have)
            if (op == "<=" and d > limit) or (op == ">=" and d < limit):
                return False
    return True


def find(docs, spec):
    parts = dict(p.split("=", 1) for p in spec.split(";"))
    per = parts.pop("per", None)
    flt = ";".join(f"{k}={v}" for k, v in parts.items())
    hits = [d for d in docs if matches(d, flt)]
    if per:
        counts = Counter(d[COL.get(per, per)] for d in hits)
        return counts
    return hits


def access(user, library, users, perms):
    groups = {u["Group"] for u in users if u["User"] == user} | {"All Staff"} if user else set()
    # everyone is in All Staff in this demo; a user's own group adds rights on top
    best = "None"
    for p in perms:
        if p["Library"] == library and p["Group"] in groups and RANK[p["PermissionLevel"]] > RANK[best]:
            best = p["PermissionLevel"]
    return best


def required_failures(docs, columns, cts):
    req = {c["InternalName"] for c in columns if c["Required"] == "Yes"}
    by_ct = {ct["name"]: [c for c in ct["columns"] if c in req] for ct in cts["contentTypes"]}
    bad = []
    for d in docs:
        for c in by_ct.get(d["ContentType"], []):
            if not d.get(COL.get(c, c)):
                bad.append(f"{d['DocID']} missing {c}")
    return bad


def run():
    docs, views, tests = rows("pilot_documents.csv"), rows("views.csv"), rows("acceptance_tests.csv")
    users, perms, columns = rows("test_users.csv"), rows("permissions_matrix.csv"), rows("site_columns.csv")
    cts = json.loads((DATA / "content_types.json").read_text(encoding="utf-8"))
    results = []
    for t in tests:
        if t["Type"] == "permission":
            user, lib = t["Input"].split("|")
            got = access(user, lib, users, perms)
        elif t["Input"] == "naming":
            bad = [d["FileName"] for d in docs if not NAME_RE.match(d["FileName"])]
            got = f"{len(bad)} failures" + (f" ({'; '.join(bad)})" if bad else "")
        elif t["Input"] == "required":
            bad = required_failures(docs, columns, cts)
            got = f"{len(bad)} failures" + (f" ({'; '.join(bad[:5])})" if bad else "")
        else:
            res = find(docs, t["Input"])
            got = str(sorted(set(res.values()))[0]) if isinstance(res, Counter) and len(set(res.values())) == 1 \
                else (str(dict(res)) if isinstance(res, Counter) else str(len(res)))
        ok = got.split(" (")[0] == t["Expected"]
        results.append((t["TestID"], t["Description"], t["Expected"], got, ok))

    view_lines = []
    for v in views:
        lib_docs = [d for d in docs if d["Library"] == v["Library"]]
        res = [matches(d, v["Filter"]) for d in lib_docs]
        count = "n/a (column not in export)" if None in res else str(sum(res))
        view_lines.append(f"| {v['Library']} | {v['ViewName']} | `{v['Filter'] or '—'}` | {v['GroupBy'] or '—'} | {count} |")

    passed = sum(r[4] for r in results)
    out = [f"# INDEX acceptance report (pilot set, as of {TODAY})", "",
           f"**{passed} of {len(results)} tests passed.**", "",
           "| Test | What | Expected | Got | Result |", "|---|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {'✅' if r[4] else '❌'} |" for r in results]
    out += ["", "## Saved views (items in pilot set)", "", "| Library | View | Filter | Group by | Items |",
            "|---|---|---|---|---|"] + view_lines
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs/acceptance-report.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{passed}/{len(results)} passed -> docs/acceptance-report.md")
    return results


if __name__ == "__main__":
    sys.exit(0 if all(r[4] for r in run()) else 1)
