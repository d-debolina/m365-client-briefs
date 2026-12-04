import sys, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from vetted import status_for, latest, clearance, evaluate

REQ = {"remind_days": "30"}
T = dt.date(2027, 5, 17)
def doc(expiry="", verification="Verified", issued="2026-06-01"):
    return {"expiry": expiry, "verification": verification, "issued": issued}

def test_missing():          assert status_for(REQ, None, T) == "Missing"
def test_pending():          assert status_for(REQ, doc("2028-01-01", "Pending review"), T) == "Pending review"
def test_no_expiry_valid():  assert status_for(REQ, doc(""), T) == "Valid"
def test_expired():          assert status_for(REQ, doc("2027-05-16"), T) == "Expired"
def test_expires_today_is_expiring_not_expired():
    assert status_for(REQ, doc("2027-05-17"), T) == "Expiring"
def test_expiring_window():  assert status_for(REQ, doc("2027-06-16"), T) == "Expiring"
def test_outside_window():   assert status_for(REQ, doc("2027-06-17"), T) == "Valid"
def test_renewal_wins():
    old, new = doc("2027-05-01", issued="2026-05-01"), doc("2028-05-01", issued="2027-05-02")
    assert latest([old, new]) is new
def test_blocking_only_blocks():
    rows = [{"employee_id": "E1", "blocking": "no", "status": "Expired"},
            {"employee_id": "E2", "blocking": "yes", "status": "Expiring"},
            {"employee_id": "E3", "blocking": "yes", "status": "Missing"}]
    assert clearance(rows) == {"E1": True, "E2": True, "E3": False}
def test_sample_data_has_a_new_starter_not_cleared():
    clr = clearance(evaluate(T))
    assert clr["EMP-1013"] is False
