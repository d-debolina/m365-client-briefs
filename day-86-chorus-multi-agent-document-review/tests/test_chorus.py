import csv, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import chorus_check as cc
import draft_memo as dm


def fields(case_id):
    return {f["field"] for f in cc.check(cc.load_case(case_id))}


def test_clean_pack_has_no_findings():
    assert cc.check(cc.load_case("CASE-1001")) == []
    assert cc.route(cc.load_case("CASE-1001"), []) == "single-approval"


def test_po_amount_mismatch_is_found_and_returned_to_owner():
    ex = cc.load_case("CASE-1002")
    f = cc.check(ex)
    assert "amount" in {x["field"] for x in f}
    assert cc.route(ex, f) == "return-to-owner"


def test_currency_and_terms_drift_found():
    assert {"currency", "payment_terms"} <= fields("CASE-1003")


def test_supplier_name_and_invoice_amount_found():
    assert {"supplier", "invoice_amount"} <= fields("CASE-1004")


def test_invoice_before_contract_start_found():
    assert "service_not_started" in fields("CASE-1005")


def test_high_value_clean_pack_needs_two_stages():
    ex = cc.load_case("CASE-1006")
    assert cc.check(ex) == [] and cc.route(ex, []) == "two-stage-approval"


def test_memo_is_always_a_draft_with_sources():
    dm.make_template()
    path, values = dm.draft("CASE-1003", date="2027-01-01")
    assert path.exists() and values["status"].startswith("DRAFT")
    assert "CASE-1003/contract.md" in values["sources"]


def test_audit_sample_covers_every_step_in_order():
    rows = list(csv.DictReader(open(ROOT / "data" / "audit-sample.csv")))
    assert [r["chr_step"] for r in rows] == ["read", "check", "draft", "approval-sent", "approval-decided"]
    assert rows[-1]["chr_actor"].endswith("@contoso.example")  # a person decided, not the agent
