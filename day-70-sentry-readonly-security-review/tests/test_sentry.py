import csv, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sentry  # noqa: E402


def test_runs_and_sorts_by_severity():
    findings = sentry.main()
    order = [sentry.SEV[f["severity"]] for f in findings]
    assert order == sorted(order) and findings[0]["severity"] == "Critical"

def test_inherited_owner_points_to_management_group():
    f = [x for x in sentry.identity() if "Inactive account is Owner" in x["finding"]][0]
    assert "mg-fabrikam" in f["recommended_fix"]

def test_break_glass_exclusion_is_not_flagged():
    ex = [x for x in sentry.identity() if "exclusion" in x["finding"]]
    assert ex and all("bg-admin" not in x["evidence"] for x in ex)

def test_inbox_rule_is_client_supplied():
    r = [x for x in sentry.m365() if "Inbox rule" in x["finding"]][0]
    assert r["status"] == "client-supplied"

def test_evidence_log_has_every_column():
    with open(ROOT / "out" / "evidence-log.csv") as fh:
        assert csv.DictReader(fh).fieldnames == sentry.COLS

def test_https_only_open_port_not_flagged():
    assert not any("Port 443" in x["finding"] for x in sentry.network_data())
