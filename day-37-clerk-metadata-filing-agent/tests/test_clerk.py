import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "scripts"))
from route import load_rules, decide, plan  # noqa: E402

RULES = load_rules()


def test_complete_invoice_is_ready():
    meta = {"DocType": "Invoice", "Vendor": "Fabrikam", "InvoiceNumber": "1", "InvoiceDate": "2027-01-01", "Amount": 10, "Department": "IT"}
    r = decide(meta, RULES, set())
    assert r["Status"] == "Ready" and r["Destination"] == "Finance-Invoices"


def test_missing_department_needs_info():
    meta = {"DocType": "Invoice", "Vendor": "Northwind", "InvoiceNumber": "2207", "InvoiceDate": "2027-02-03", "Amount": 1, "Department": None}
    r = decide(meta, RULES, set())
    assert r["Status"] == "Needs info" and r["Missing"] == "Department"


def test_unknown_type_goes_to_human():
    assert decide({"DocType": "Credit note"}, RULES, set())["Status"] == "Needs review"


def test_duplicate_invoice_detected():
    seen = set()
    meta = {"DocType": "Invoice", "Vendor": "Fabrikam", "InvoiceNumber": "X1", "InvoiceDate": "2027-01-01", "Amount": 1, "Department": "IT"}
    assert decide(meta, RULES, seen)["Status"] == "Ready"
    assert decide(dict(meta), RULES, seen)["Status"] == "Duplicate"


def test_sample_plan_counts():
    docs = json.loads((HERE / "data" / "intake-documents.json").read_text())
    rows = plan(docs, RULES)
    counts = {s: sum(r["Status"] == s for r in rows) for s in ("Ready", "Needs info", "Needs review", "Duplicate")}
    assert counts == {"Ready": 6, "Needs info": 4, "Needs review": 1, "Duplicate": 1}
