import datetime as dt, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import relay  # noqa: E402


def setup():
    inbox, live, win = relay.load()
    return inbox, live, relay.ts(win["window_start_utc"]), relay.ts(win["window_end_utc"])


def test_only_inside_the_window():
    inbox, live, start, end = setup()
    todo, _ = relay.plan(inbox, live, start, end)
    assert todo and all(start <= relay.ts(m["received_utc"]) < end for m in todo)


def test_newest_day_first():
    inbox, live, start, end = setup()
    todo, per_day = relay.plan(inbox, live, start, end)
    days = [d for d, _ in per_day]
    assert days == sorted(days, reverse=True)
    assert todo[0]["received_utc"] > todo[-1]["received_utc"]


def test_skips_tagged_live_and_duplicates():
    inbox, live, start, end = setup()
    todo, _ = relay.plan(inbox, live, start, end)
    ids = [m["internet_message_id"] for m in todo]
    assert len(ids) == len(set(ids))
    assert not any("RELAY-Sent" in m["categories"] for m in todo)
    assert not set(ids) & live


def test_interrupted_run_resumes_without_double_sends():
    inbox, live, start, end = setup()
    todo, _ = relay.plan(inbox, live, start, end)
    log = relay.simulate(todo, 3, 4000, stop_after=10)
    todo2, _ = relay.plan(inbox, live, start, end, already_sent={r["internet_message_id"] for r in log})
    log = relay.simulate(todo2, 3, 4000, sent_log=log)
    r = relay.reconcile(log, live, start, end)
    assert r["sent"] == len(todo) and not r["duplicates"] and not r["outside_window"]


def test_daily_cap_spreads_the_sends():
    inbox, live, start, end = setup()
    todo, _ = relay.plan(inbox, live, start, end)
    log = relay.simulate(todo, 3, 20, t0=dt.datetime(2027, 2, 10, 8, 0))
    first, last = relay.ts(log[0]["sent_utc"]), relay.ts(log[-1]["sent_utc"])
    assert (last - first) > dt.timedelta(hours=24)
