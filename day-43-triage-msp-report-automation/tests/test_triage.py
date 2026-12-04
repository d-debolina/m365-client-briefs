import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from triage import classify, validate, decide, retry_policy, TYPES
EM = {e["message_id"] + e["subject"]: e for e in json.load(open(pathlib.Path(__file__).resolve().parents[1] / "data" / "sample_emails.json"))}
def get(i): return [e for e in EM.values() if e["message_id"] == f"<m{i:03d}@" + e["message_id"].split("@")[1]][0]

def test_failed_backup_creates_ticket():  assert decide(get(1), set())["action"] == "create_ticket"
def test_successful_backup_only_logged(): assert decide(get(2), set())["action"] == "log_only"
def test_patch_with_missing_critical():   assert decide(get(3), set())["action"] == "create_ticket"
def test_high_alert_is_p1():              assert decide(get(5), set())["priority"] == "P1"
def test_licence_is_note_only():          assert decide(get(7), set())["action"] == "add_note"
def test_missing_customer_goes_to_person():
    r = decide(get(8), set()); assert r["action"] == "exception" and "customer_code" in r["reason"]
def test_newsletter_unrecognised():       assert decide(get(9), set())["action"] == "exception"
def test_injection_text_in_subject_changes_nothing():
    r = decide(get(10), set()); assert r["action"] == "create_ticket" and r["priority"] == "P1"
def test_duplicate_email_skipped():
    seen = set(); first = decide(get(1), seen); seen.add(first["key"])
    assert decide(get(1), seen)["action"] == "skip"
def test_bad_number_is_exception():
    r = decide(get(12), set()); assert r["action"] == "exception"
def test_retry_policy():
    assert retry_policy(429).startswith("retry") and retry_policy(400).startswith("exception") and retry_policy(409).startswith("done")
