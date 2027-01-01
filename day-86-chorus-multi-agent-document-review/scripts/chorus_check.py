"""CHORUS mismatch checker: compares values across the documents of one case.

Runs locally (python scripts/chorus_check.py) and is imported by the Azure Function in azure-function/.
The Checker child agent calls it through an agent flow and gets back compact JSON findings.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RULES = json.loads((ROOT / "data" / "rules.json").read_text())
ORDER = ["quote", "purchase-order", "contract", "invoice"]


def check(extracted, rules=RULES):
    """Return a list of findings: {field, severity, documents, values, message}."""
    docs = extracted["documents"]
    out = []
    sev = rules["severity"]

    # 1. Fields that must be identical in every document
    for field in rules["compare_fields"]:
        values = {k: docs[k][field] for k in ORDER if k in docs}
        if len(set(values.values())) > 1:
            out.append({"field": field, "severity": sev[field], "documents": list(values),
                        "values": values, "message": f"{field} differs across documents"})

    # 2. Annual value: quote, PO and contract within tolerance of the contract
    base = docs["contract"]["amount"]
    tol = rules["amount_tolerance_percent"] / 100
    for k in ["quote", "purchase-order"]:
        if abs(docs[k]["amount"] - base) > base * tol:
            out.append({"field": "amount", "severity": sev["amount"], "documents": [k, "contract"],
                        "values": {k: docs[k]["amount"], "contract": base},
                        "message": f"{k} amount differs from contract by more than {rules['amount_tolerance_percent']}%"})

    # 3. Invoice should be the quarter's share of the contract value
    inv = docs["invoice"]
    expected = round(base * rules["invoice_share_of_annual"][inv["invoice_period"]])
    if abs(inv["amount"] - expected) > expected * tol:
        out.append({"field": "invoice_amount", "severity": sev["invoice_amount"], "documents": ["invoice", "contract"],
                    "values": {"invoice": inv["amount"], "expected": expected},
                    "message": "invoice amount is not the expected quarterly share of the contract"})

    # 4. The contract must have started by the end of the invoiced quarter
    q_end = rules["quarter_end"][inv["invoice_period"]]
    if docs["contract"]["start_date"] > q_end:
        out.append({"field": "service_not_started", "severity": sev["service_not_started"],
                    "documents": ["invoice", "contract"],
                    "values": {"invoice_period_end": q_end, "contract_start": docs["contract"]["start_date"]},
                    "message": "invoice covers a quarter that ends before the contract starts"})
    return out


def route(extracted, findings, rules=RULES):
    """Decide the human step. The agent never approves anything itself."""
    if any(f["severity"] == "high" for f in findings):
        return "return-to-owner"          # owner must fix documents first
    if extracted["documents"]["contract"]["amount"] > rules["second_approver_above"]:
        return "two-stage-approval"       # case owner, then finance lead
    return "single-approval"              # case owner approves the memo


def load_case(case_id):
    return json.loads((ROOT / "data" / "cases" / case_id / "extracted.json").read_text())


if __name__ == "__main__":
    ids = sys.argv[1:] or [c["case_id"] for c in json.loads((ROOT / "data" / "cases.json").read_text())]
    lines = ["# CHORUS findings (fictional data)", "", "| Case | Findings | Route |", "|---|---|---|"]
    for cid in ids:
        ex = load_case(cid)
        f = check(ex)
        lines.append(f"| {cid} | {'; '.join(x['message'] for x in f) or 'none'} | {route(ex, f)} |")
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out" / "findings.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
