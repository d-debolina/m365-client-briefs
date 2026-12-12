import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import haven  # noqa: E402


def test_target_config_has_no_fails():
    res = haven.check(haven.load_json(ROOT / "config" / "controls.json"))
    assert [r for r in res if r[1] == "FAIL"] == []


def test_draft_catches_lockout_and_break_glass():
    res = haven.check(haven.load_json(ROOT / "data" / "controls-draft.json"))
    fails = {r[0]: r[2] for r in res if r[1] == "FAIL"}
    assert any("locks remote staff out" in k or "lock remote staff out" in k for k in fails)
    assert "Windows 365" in fails["R4 CA01 doesn't lock remote staff out of their own Cloud PC"]
    assert "HAVEN-CA01" in fails["R6 Emergency access accounts excluded from every CA policy"]
    assert "clipboard" in fails["R4 No copy-out: clipboard, drive, printer and USB redirection blocked"]


def test_sizing_gives_accounting_users_8gb():
    r = haven.size()
    sizes = {name: s for name, _, s, _ in r["rows"]}
    assert sizes["Amara Okafor"] == "2vCPU/8GB/128GB"
    assert sizes["Priya Nair"] == "2vCPU/4GB/128GB"
    assert len(r["rows"]) == 3


def test_cost_adds_up():
    r = haven.size()
    assert r["people"] == 5
    assert abs(r["total"] - (r["m365"] + r["cloud"] + r["backup"])) < 0.01
