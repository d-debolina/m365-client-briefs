import sys, pathlib, shutil, pytest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import scribe
from openpyxl import load_workbook

@pytest.fixture
def table(tmp_path, monkeypatch):
    monkeypatch.setattr(scribe, "ROOT", tmp_path)
    (tmp_path / "w").mkdir()
    t = {}
    for aid, who, st in [("A1", "adele@contoso.example", "Draft"), ("A2", "lee@contoso.example", "Submitted")]:
        shutil.copy(ROOT / "data" / "assessment-template.xlsx", tmp_path / "w" / f"{aid}.xlsx")
        t[aid] = {"AssessmentID": aid, "AssigneeEmail": who, "WorkbookPath": f"w/{aid}.xlsx", "Status": st}
    return t

FULL = {q["id"]: q["options"][0] for q in scribe.QUESTIONS}

def test_save_writes_only_mapped_cells_and_keeps_formulas(table, tmp_path):
    scribe.save("ADELE@contoso.example", "A1", {"Q02": "Recommend"}, table=table)
    wb = load_workbook(tmp_path / "w" / "A1.xlsx")
    assert wb["Business Input"]["C6"].value == "Recommend"
    assert str(wb["Summary"]["B4"].value).startswith("=IF(")

def test_cross_user_write_is_blocked(table):
    with pytest.raises(scribe.Refused, match="someone else"):
        scribe.save("lee@contoso.example", "A1", {"Q01": "IT only"}, table=table)

def test_submitted_workbook_is_blocked(table):
    with pytest.raises(scribe.Refused, match="already submitted"):
        scribe.save("lee@contoso.example", "A2", {"Q01": "IT only"}, table=table)

def test_value_outside_dropdown_is_refused(table):
    with pytest.raises(scribe.Refused, match="allowed answers"):
        scribe.save("adele@contoso.example", "A1", {"Q03": "Maybe"}, table=table)

def test_submit_needs_all_16_answers(table):
    with pytest.raises(scribe.Refused, match="All 16"):
        scribe.save("adele@contoso.example", "A1", {"Q01": "IT only"}, submit=True, table=table)
    r = scribe.save("adele@contoso.example", "A1", FULL, submit=True, table=table)
    assert r["readiness"] == 100 and table["A1"]["Status"] == "Submitted"

def test_risk_tier_rules():
    assert scribe.summary(FULL)["risk_tier"] == "Medium"   # Q03/Q04/Q09 'Yes' carry weight 3+4+3
    risky = {q["id"]: q["options"][2] for q in scribe.QUESTIONS}
    assert scribe.summary(risky)["risk_tier"] == "High"
    assert scribe.summary({"Q01": "IT only"})["risk_tier"] == "Incomplete"
