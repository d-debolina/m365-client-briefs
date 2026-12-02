import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import sync_simulator as s
from security_check import visible_properties, visible_units

def run():
    jobs, keymap, events = s.load(); return jobs, dict(s.process(events, jobs, keymap))

def test_duplicates_are_skipped_once():
    jobs, keymap, events = s.load(); out = s.process(events, jobs, keymap)
    assert sum(1 for _, o in out if o == "duplicate-skipped") == 3

def test_older_event_never_overwrites_newer():
    jobs, log = run(); assert log["evt-0999"].startswith("stale-ignored")
    assert jobs["JOB-26001"]["status"] == "Active" and jobs["JOB-26001"]["last_synced_at"] == "2026-11-10T09:00:00Z"

def test_unknown_external_id_is_parked():
    _, log = run(); assert log["evt-2000"] == "needs-mapping"

def test_unit_contact_sees_one_unit_only():
    assert visible_units("Unit", "PR-GA1-U03") == {"PR-GA1-U03"}

def test_region_contact_cannot_see_other_region():
    assert not any(p.startswith("PR-FL") for p in visible_properties("Region", "RG-TX"))

def test_portfolio_contact_sees_both_regions():
    ps = visible_properties("Portfolio", "PF-01"); assert any("TX" in p for p in ps) and any("FL" in p for p in ps)
