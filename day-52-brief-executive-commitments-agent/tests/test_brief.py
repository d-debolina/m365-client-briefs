import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import brief  # noqa: E402

PEOPLE, EMAILS, EXISTING, TRANSCRIPTS = brief.load()
R = brief.extract(PEOPLE, EMAILS, EXISTING, TRANSCRIPTS)


def summaries(key):
    return [c["summary"] for c in R[key]]


def test_marketing_email_is_ignored():
    assert R["ignored"] == [{"source": "M04", "reason": "sender not in the responsibility map"}]


def test_department_commitment_goes_to_department_head():
    c = next(c for c in R["commitments"] if "Fabrikam" in c["summary"])
    assert c["owner_id"] == "P04" and c["due"] == "2027-02-04"


def test_forwarded_reminder_and_meeting_repeat_are_duplicates():
    dup_of = {d["duplicate_of"] for d in R["duplicates"]}
    assert {"C-0101", "C-0104", "C-0107"} == dup_of


def test_idea_is_not_a_commitment():
    assert not [s for s in summaries("commitments") if "website" in s.lower()]


def test_commitment_without_date_is_flagged():
    c = next(c for c in R["commitments"] if "Copilot pilot" in c["summary"] and c["owner_id"] == "P08" and not c["due"])
    assert c["needs_date"] is True


def test_decisions_are_kept_separately():
    assert len(R["decisions"]) == 3 and all(d["owner_id"] is None for d in R["decisions"])


def test_briefing_lists_overdue_items():
    md = brief.briefing(R, EXISTING, PEOPLE, "2027-02-03")
    overdue = md.split("## 🔴")[1].split("##")[0]
    assert "C-0102" in overdue and "Confirm the tracker is complete" in overdue


def test_monday_payload_uses_owner_email():
    items = brief.monday_items(R)
    assert len(items) == len(R["commitments"])
    assert "contoso-group.example" in items[0]["variables"]["cols"]
