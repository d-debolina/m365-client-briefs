"""CLERK routing logic, the same rules the agent flow uses.

For every document in the Intake library:
  * unknown document type            -> status "Needs review" (a human decides; no AI guess is filed)
  * duplicate of an earlier document -> status "Duplicate" (same type + key fields)
  * any required column missing      -> status "Needs info" + list of missing columns (the agent asks for these)
  * otherwise                        -> status "Ready" + destination library (the flow moves it)

Run: python scripts/route.py   -> writes out/filing-plan.csv
"""
import csv, json, pathlib

HERE = pathlib.Path(__file__).resolve().parents[1]

KEY_FIELDS = {"Invoice": ["Vendor", "InvoiceNumber"], "Purchase order": ["PONumber"]}


def load_rules(path=HERE / "data" / "routing-rules.csv"):
    with open(path, newline="") as f:
        return {r["DocType"]: {"library": r["DestinationLibrary"], "required": r["RequiredColumns"].split(";")}
                for r in csv.DictReader(f)}


def decide(meta, rules, seen_keys):
    doc_type = meta.get("DocType")
    if doc_type not in rules:
        return {"Status": "Needs review", "Destination": "", "Missing": "", "Reason": f"no rule for '{doc_type}'"}
    rule = rules[doc_type]
    keys = KEY_FIELDS.get(doc_type)
    if keys and all(meta.get(k) for k in keys):
        key = (doc_type,) + tuple(str(meta[k]).strip().lower() for k in keys)
        if key in seen_keys:
            return {"Status": "Duplicate", "Destination": "", "Missing": "", "Reason": "same type and key fields as an earlier file"}
        seen_keys.add(key)
    missing = [c for c in rule["required"] if meta.get(c) in (None, "")]
    if missing:
        return {"Status": "Needs info", "Destination": rule["library"], "Missing": ";".join(missing), "Reason": "ask the owner"}
    return {"Status": "Ready", "Destination": rule["library"], "Missing": "", "Reason": "all required columns filled"}


def plan(docs, rules):
    seen, rows = set(), []
    for d in docs:
        rows.append({"File": d["file"], "DocType": d["extracted"].get("DocType"), **decide(d["extracted"], rules, seen)})
    return rows


if __name__ == "__main__":
    docs = json.loads((HERE / "data" / "intake-documents.json").read_text())
    rows = plan(docs, load_rules())
    out = HERE / "out"; out.mkdir(exist_ok=True)
    with open(out / "filing-plan.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    for status in ("Ready", "Needs info", "Needs review", "Duplicate"):
        print(f"{status:13} {sum(r['Status'] == status for r in rows)}")
