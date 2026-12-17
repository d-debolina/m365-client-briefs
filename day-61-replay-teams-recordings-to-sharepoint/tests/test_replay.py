import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import replay

def test_routing_and_triage_counts():
    copies, triage = replay.plan()
    assert len(copies) == 7 and len(triage) == 3

def test_duplicate_notification_is_ignored():
    _, triage = replay.plan()
    assert any(t["recordingId"] == "rec-m01" and "duplicate" in t["reason"] for t in triage)

def test_organizer_group_rule_routes_hr_meeting():
    copies, _ = replay.plan()
    hr = [c for c in copies if c["recordingId"] == "rec-m06"][0]
    assert hr["rule"] == "R5" and hr["targetFolder"].startswith("/sites/HR/")

def test_file_names_are_safe():
    assert replay.safe_name('[CLIENT-ACME] Q1: plan / "draft"?') == "Q1- plan - -draft"
    for c in replay.plan()[0]:
        assert not replay.BAD.search(c["recordingFile"])

def test_vtt_merges_same_speaker():
    md = replay.vtt_to_md((replay.DATA / "transcripts" / "tr-m01.vtt").read_text())
    assert md.count("**Ava Fabrikam**") == 2 and "last week" in md
