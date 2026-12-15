import datetime as dt, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import notary  # noqa: E402

TODAY = dt.date(2027, 3, 8)


def test_triage_skips_duplicates_and_protected():
    rows, log = notary.triage(TODAY)
    assert len(rows) == 10
    assert sum(1 for _, rule, _ in log if rule == "duplicate") == 2
    assert all(r["source_message_id"] != "m-009" for r in rows)  # protected client never becomes a task


def test_nothing_is_silently_dropped():
    rows, log = notary.triage(TODAY)
    assert any(r["rule_id"] == "R12" and r["type"] == "Review" for r in rows)


def test_due_dates_skip_weekends():
    assert notary.add_working_days(dt.date(2027, 3, 12), 1) == dt.date(2027, 3, 15)  # Fri + 1 -> Mon


def test_dictation_set():
    ok, total = notary.dictate(TODAY)
    assert ok == total


def test_digest_counts():
    notary.triage(TODAY)
    d = notary.digest(TODAY)
    assert len(d["overdue"]) == 4 and len(d["to_invoice"]) == 2
