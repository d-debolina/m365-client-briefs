import sys, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sieve_check as s

EXPECTED = json.loads((ROOT / "data" / "expected-exceptions.json").read_text())


def run():
    return {iid: ex for iid, _, _, ex in s.main()}


def test_every_invoice_matches_expected_exceptions():
    got = run()
    for iid, exp in EXPECTED.items():
        assert sorted(got[iid]) == sorted(exp), iid


def test_clean_invoices_are_ready():
    got = run()
    assert got["INV-01"] == [] and got["INV-02"] == []


def test_duplicate_only_flags_second_copy():
    got = run()
    assert "DUPLICATE_INVOICE" not in got["INV-01"] and "DUPLICATE_INVOICE" in got["INV-08"]


def test_tolerance_allows_small_difference():
    refs = s.load_refs()
    inv = {"fields": {"VendorName": "Fabrikam Office Supplies", "VendorTaxId": "FB-TAX-1001", "InvoiceId": "X1",
                      "PurchaseOrder": "PO-24001", "CurrencyCode": "EUR", "SubTotal": 1260.0,
                      "TotalTax": 252.0, "InvoiceTotal": 1512.0},
           "confidence": {}}
    inv["confidence"] = {k: 0.99 for k in inv["fields"]}
    assert s.check(inv, refs, set()) == []   # 1260 is within 2% of 1240


def test_low_confidence_goes_to_human():
    assert "LOW_CONFIDENCE" in run()["INV-09"]
