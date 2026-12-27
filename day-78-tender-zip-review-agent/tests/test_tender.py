import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import tender

def test_naive_flow_loses_five_entries():
    n, *_ = tender.run()
    assert sum(r["reached_review"] == "yes" for r in n) == 4 and len(n) == 9

def test_fixed_flow_accounts_for_every_entry():
    _, f, reviews, *_ = tender.run()
    assert all(r["reached_review"] in ("yes", "skipped", "expanded") for r in f)
    assert len(reviews) == 8

def test_folders_skipped_and_nested_zip_opened():
    _, f, *_ = tender.run()
    assert any(r["path"] == "Drawings/" and r["reached_review"] == "skipped" for r in f)
    assert any(r["path"] == "Addenda.zip/Addendum-01.pdf" and r["reached_review"] == "yes" for r in f)

def test_long_pdf_split_and_hold_point_found():
    _, f, _, s, _ = tender.run()
    assert any("2 parts" in r["reason"] for r in f)
    assert "Engineer hold point before pour" in s["risks"]   # lives on page 37

def test_one_review_and_addendum_wins():
    *_, s, _ = tender.run()
    assert s["closing_date"] == "2027-03-19" and s["closing_date_source"] == "addendum"
    assert "glazing" in s["trades"]

def test_no_rfqs_without_approval_and_never_sent():
    *_, q = tender.run()
    assert q == []
    *_, q = tender.run(approved=True)
    assert len(q) == 6 and all(r["status"] == "DRAFT – not sent" for r in q)
