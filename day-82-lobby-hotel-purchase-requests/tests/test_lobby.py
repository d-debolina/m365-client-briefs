import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import lobby

SUP = [{"SupplierId": "SUP-1", "Name": "Fabrikam Linen", "EmailDomain": "fabrikam-linen.example", "Department": "Housekeeping"}]
APPR = [{"Department": "Housekeeping", "Approver": "ana@contoso.example", "SecondApprover": "gm@contoso.example", "SecondApprovalAbove": "1500"}]

def mail(**kw):
    m = {"InternetMessageId": "<a@x>", "From": "orders@fabrikam-linen.example", "Attachment": "Order-1.pdf"}; m.update(kw); return m

def test_known_supplier_pdf_goes_to_approval():
    action, sup, _ = lobby.classify(mail(), SUP, set())
    assert action == "approve" and sup["Department"] == "Housekeeping"

def test_same_message_twice_is_skipped():
    assert lobby.classify(mail(), SUP, {"<a@x>"})[0] == "skip"

def test_non_pdf_and_unknown_supplier_go_to_review_not_approval():
    assert lobby.classify(mail(Attachment="scan.jpg"), SUP, set())[0] == "review"
    assert lobby.classify(mail(From="sales@new-vendor.example"), SUP, set())[0] == "review"

def test_second_approver_only_above_threshold():
    assert lobby.approvers_for("Housekeeping", "900", APPR) == ["ana@contoso.example"]
    assert lobby.approvers_for("Housekeeping", "2400", APPR) == ["ana@contoso.example", "gm@contoso.example"]

def test_reference_is_padded_and_unique_per_item():
    assert lobby.reference("2027", 42) == "PR-2027-00042"
    assert lobby.reference("2027", 42) != lobby.reference("2027", 43)

def test_briefing_and_tables_post():
    ev = [{"Date": "2027-01-05", "Start": "18:00", "End": "22:00", "Event": "Launch", "Room": "Ballroom",
           "InCharge": "Mia", "Phone": "555-0101", "OnSiteFrom": "16:00", "OnSiteTo": "23:00"}]
    assert "Mia (555-0101), on site 16:00–23:00" in lobby.briefing(ev, "2027-01-05")
    assert "No events" in lobby.briefing(ev, "2027-01-06")
    snap = {"date": "2027-01-05", "taken_at": "2027-01-05T16:00:00",
            "tables": [{"table": "T1", "seats": 2, "booked": 1}, {"table": "T2", "seats": 8, "booked": 0}]}
    assert "booked: 1 of 2" in lobby.tables_post(snap) and "T2 (8)" in lobby.tables_post(snap)
