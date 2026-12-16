import datetime as dt, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import cabin  # noqa: E402

TODAY = dt.date(2027, 6, 14)


def test_working_days_skip_weekend_and_site_closed_days():
    assert cabin.add_work(dt.date(2027, 5, 28), 1) == dt.date(2027, 6, 1)  # Fri + 1 -> Tue (31 May closed)


def test_baseline_handover_dates():
    assert cabin.schedule("Lakeview")[1] == dt.date(2027, 7, 16)
    assert cabin.schedule("Pinecrest")[1] == dt.date(2027, 8, 24)


def test_critical_delay_moves_handover_but_float_absorbs_window_delay():
    only_windows = cabin.schedule("Lakeview", {"T14": 8})[1]
    assert only_windows == dt.date(2027, 7, 16)          # 13 days of float absorb 8
    assert cabin.delay_impact()["Lakeview"] == 4          # the inspection delay is on the critical path


def test_reminders_find_the_three_late_tasks():
    r = cabin.reminders(TODAY)
    assert {(p, t["id"]) for p, t in r["overdue"]} == {("Lakeview", "T13"), ("Pinecrest", "T09"), ("Pinecrest", "T14")}


def test_weekly_owner_email_hides_internal_change_orders():
    cabin.weekly(TODAY)
    text = (cabin.OUT / f"weekly-{TODAY}.md").read_text()
    assert "bathroom fan circuit" not in text and "Kitchen cabinet finish" in text
