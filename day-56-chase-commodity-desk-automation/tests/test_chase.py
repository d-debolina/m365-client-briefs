import sys, pathlib
from datetime import date
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import chase

TRADES, RULES, MAIL = chase.load()
EVENTS = chase.classify(TRADES, MAIL)
BY_ID = {e["email"]: e for e in EVENTS}


def test_risky_email_is_never_automated():
    assert BY_ID["M-008"]["action"] == "hold-for-human"


def test_forwarded_resend_is_a_duplicate():
    assert BY_ID["M-004"]["action"] == "duplicate"
    assert BY_ID["M-004"]["duplicates"] == ["BL", "INV"]


def test_vessel_name_match_needs_the_right_sender():
    assert BY_ID["M-002"]["trade"] == "T-2042" and BY_ID["M-002"]["matched_by"] == "vessel name"


def test_body_mention_without_file_is_not_a_receipt():
    # M-005 says the insurance certificate "was sent with the invoice last week" but attaches neither
    assert BY_ID["M-005"]["documents"] == ["PHY", "QQC"]


def test_checklist_counts_and_drafts():
    rows = chase.checklist(TRADES, RULES, EVENTS, date(2027, 3, 15))
    states = [r["state"] for r in rows]
    assert (states.count("Received"), states.count("Overdue")) == (11, 9)
    md = chase.drafts(TRADES, rows)
    assert md.count("## To:") == 3 and "DRAFTS, not sent" in md


def test_bank_detail_changes_stay_manual():
    ranked, _ = chase.score()
    assert ranked[-1]["id"] == "OP-07" and ranked[-1]["recommendation"].startswith("Keep manual")
