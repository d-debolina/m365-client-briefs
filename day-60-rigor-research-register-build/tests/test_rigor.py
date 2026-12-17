import csv, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import rigor

def test_workbook_matches_spec_counts():
    lists, fields, views = rigor.load()
    assert len(lists) == 10 and len(fields["ResearchRegister"]) == 74 and len(views) == 84

def test_lookup_threshold_is_caught():
    high = [f for f in rigor.validate(write=False) if f["severity"] == "High"]
    assert any("Portfolio - everything" in f["where"] and f["rule"].startswith("R3") for f in high)

def test_joins_count_projected_and_system_people():
    _, fields, _ = rigor.load()
    v = {"fields": "PI;PI.Department;Author;Created;Title"}
    assert rigor.joins_in_view(v, fields["ResearchRegister"]) == 3

def test_sample_data_is_synthetic():
    assert not [f for f in rigor.validate(write=False) if f["rule"].startswith("R8") or f["rule"].startswith("R7")]

def test_provision_and_uat_outputs():
    rigor.provision(); rows = rigor.uat()
    ps = (rigor.OUT / "provision.ps1").read_text()
    assert "Add-PnPFieldFromXml" in ps and "ClientSecret" not in ps
    assert len(rows) == 8 * 2 + 5 + 3 + 1
