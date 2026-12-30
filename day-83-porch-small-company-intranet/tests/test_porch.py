import sys, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import porch

PEOPLE = {"P1": {"Name": "Avery Stone"}}

def req(**kw):
    r = {"RequestId": "TO-1", "PersonId": "P1", "Type": "Time off", "Start": "2027-01-11", "End": "2027-01-12",
         "Status": "Approved", "PrivateReason": "Medical appointment"}; r.update(kw); return r

def test_only_approved_requests_reach_the_calendar():
    assert porch.calendar_entry(req(Status="Pending"), PEOPLE) is None
    assert porch.calendar_entry(req(Status="Rejected"), PEOPLE) is None
    assert porch.calendar_entry(req(), PEOPLE)["Title"] == "Avery Stone – Away"

def test_private_reason_never_appears():
    e = porch.calendar_entry(req(), PEOPLE)
    assert "Medical" not in " ".join(e.values())

def test_org_tree_nests_by_manager():
    staff = [{"Id": "A", "Name": "Ann", "JobTitle": "MD", "Office": "N", "ManagerId": ""},
             {"Id": "B", "Name": "Ben", "JobTitle": "PM", "Office": "N", "ManagerId": "A"}]
    assert porch.org_tree(staff).splitlines() == ["- **Ann**, MD (N)", "  - **Ben**, PM (N)"]

def test_missing_manager_is_reported():
    assert porch.orphans([{"Id": "B", "Name": "Ben", "ManagerId": "ZZ"}]) == ["Ben"]

def test_sop_review_status():
    s = {"LastReviewed": "2026-06-15", "ReviewEveryMonths": "6"}
    assert porch.review_status(s, dt.date(2027, 1, 4))[1] == "Overdue"
    assert porch.review_status(dict(s, LastReviewed="2026-07-20"), dt.date(2027, 1, 4))[1] == "Due soon"
    assert porch.review_status(dict(s, ReviewEveryMonths="12"), dt.date(2027, 1, 4))[1] == "OK"

def test_permission_check_flags_everyone_edit_and_open_hr():
    issues = porch.permission_issues([{"Area": "SOP library", "Group": "Everyone", "Level": "Edit"},
                                      {"Area": "HR & Payroll library", "Group": "Everyone", "Level": "Read"},
                                      {"Area": "SOP library", "Group": "Everyone", "Level": "Read"}])
    assert len(issues) == 2
