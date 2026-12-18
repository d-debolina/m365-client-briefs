import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import inbox

def test_sample_design_is_clean():
    r = inbox.run()
    assert r["mailbox_issues"] == [] and r["dns_issues"] == []

def test_every_send_counts_against_the_delegate():
    r = inbox.run()
    assert {p["counted_against"] for p in r["plan"]} == {"maya.lee@contoso-homes.example"}
    assert r["peak"] < inbox.RECIPIENT_RATE_LIMIT

def test_no_consent_and_suppressed_are_skipped():
    r = inbox.run()
    reasons = dict(r["skipped"])
    assert reasons["P-009"] == "no consent basis recorded"
    assert reasons["P-013"] == "on suppression list"
    assert len(r["plan"]) == 3 * (40 - len(r["skipped"]))

def test_triage_only_suppresses_hard_bounces_and_unsubscribes():
    kinds = {t["id"]: (t["kind"], t["suppress"]) for t in inbox.run()["triage"]}
    assert kinds["m1"] == ("hard-bounce", True) and kinds["m5"] == ("soft-bounce", False)
    assert kinds["m4"] == ("auto-reply", False) and kinds["m6"] == ("unsubscribe", True)

def test_dns_checker_catches_common_mistakes():
    rows = [{"type": "TXT", "host": "@", "value": "v=spf1 include:spf.protection.outlook.com -all"},
            {"type": "TXT", "host": "@", "value": "v=spf1 include:_spf.example.net ~all"},
            {"type": "TXT", "host": "_dmarc", "value": "v=DMARC1; p=none"}]
    issues = inbox.check_dns(rows, "contoso.onmicrosoft.com")
    text = " ".join(issues)
    assert "MX record missing" in text and "exactly one SPF" in text and "selector1" in text
    assert "no rua=" in text and "onmicrosoft" in text
