import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import spend

DEPTS = [{"Department": "IT", "ManagerEmail": "diego@contoso.example"}]
CFG = {"FinanceApprover": "finance@contoso.example", "FinanceThreshold": "0"}

def req(**kw):
    r = {"Department": "IT", "Requester": "lee@contoso.example", "Total": "280"}; r.update(kw); return r

def test_manager_then_finance():
    assert spend.route(req(), DEPTS, CFG)[0] == ["diego@contoso.example", "finance@contoso.example"]

def test_manager_never_approves_own_request():
    steps, note = spend.route(req(Requester="Diego@contoso.example"), DEPTS, CFG)
    assert steps == ["finance@contoso.example"] and "skipped" in note

def test_unknown_department_goes_to_finance_and_is_flagged():
    steps, note = spend.route(req(Department="Legal"), DEPTS, CFG)
    assert steps == ["finance@contoso.example"] and "flagged" in note

def test_threshold_can_skip_finance_for_small_requests():
    steps, _ = spend.route(req(Total="95"), DEPTS, dict(CFG, FinanceThreshold="500"))
    assert steps == ["diego@contoso.example"]

def test_status_cannot_jump_to_approved():
    assert not spend.can_move("Pending manager", "Approved")
    assert spend.can_move("Pending manager", "Pending finance")
    assert not spend.can_move("Approved", "Draft")

def test_kpis_count_only_approved_spend():
    rows = [
        {"Status": "Approved", "Department": "IT", "Total": "100", "Created": "2027-01-04T09:00", "FinanceDecisionAt": "2027-01-05T09:00"},
        {"Status": "Rejected by finance", "Department": "IT", "Total": "900", "Created": "2027-01-04T09:00", "FinanceDecisionAt": "2027-01-04T12:00"},
    ]
    k = spend.kpis(rows)
    assert k["approved_spend_by_department"] == {"IT": 100.0} and k["avg_hours_to_full_approval"] == 24.0
