"""RELAY: a teaching model of the backfill rules for Day 71 (not Power Automate).

Commands
  plan       which messages the backfill would forward, day by day, newest first
  simulate   pretend to send them at a steady pace, stop after --stop-after, then resume
  reconcile  check nothing was sent twice and nothing outside the window was sent

Rules (the same ones the flow uses)
  1. Work one UTC day at a time, newest day first. Query the whole day (plus one day either side, because
     mailbox search dates are not in UTC), then keep only messages whose exact receivedDateTime is inside the window.
  2. Skip anything already tagged RELAY-Sent, anything the live flow already forwarded, and any repeat of an
     Internet message ID seen earlier in the run.
  3. One send every --pace seconds (3 s = 20 a minute, under Exchange Online's 30 messages a minute),
     and never more than --daily-cap sends per rolling 24 hours from the connection's account.
"""
import argparse, csv, datetime as dt, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
CATEGORY = "RELAY-Sent"
ACTIONS_PER_MESSAGE = 4   # condition + forward + assign category + delay (see flow/flow-design.md)


def ts(s):
    return dt.datetime.strptime(s.replace("Z", ""), "%Y-%m-%dT%H:%M:%S")


def load():
    with open(DATA / "shared-mailbox-inbox.csv") as f:
        inbox = list(csv.DictReader(f))
    with open(DATA / "live-flow-log.csv") as f:
        live = {r["internet_message_id"] for r in csv.DictReader(f)}
    with open(DATA / "backfill-window.csv") as f:
        win = next(csv.DictReader(f))
    return inbox, live, win


def days_newest_first(start, end):
    d = (end - dt.timedelta(seconds=1)).date()
    while d >= start.date():
        yield d
        d -= dt.timedelta(days=1)


def plan(inbox, live, start, end, already_sent=()):
    """Return the ordered list of messages to forward, and a per-day count."""
    seen, todo, per_day = set(already_sent), [], []
    for day in days_newest_first(start, end):
        lo, hi = dt.datetime.combine(day, dt.time()), dt.datetime.combine(day, dt.time()) + dt.timedelta(days=1)
        # "Get emails (V3)" with Search Query received:<day-1>..<day+1>, then Filter array on the exact time.
        candidates = [m for m in inbox if lo - dt.timedelta(days=1) <= ts(m["received_utc"]) < hi + dt.timedelta(days=1)]
        exact = [m for m in candidates if lo <= ts(m["received_utc"]) < hi and start <= ts(m["received_utc"]) < end]
        exact.sort(key=lambda m: m["received_utc"], reverse=True)
        count = 0
        for m in exact:
            key = m["internet_message_id"]
            if CATEGORY in m["categories"].split(";") or key in live or key in seen:
                continue
            seen.add(key)
            todo.append(m)
            count += 1
        per_day.append((day.isoformat(), count))
    return todo, per_day


def simulate(todo, pace, daily_cap, stop_after=None, sent_log=None, t0=None):
    """Pretend-send. Returns rows written to the send log. Respects pace and a rolling 24 h cap."""
    sent_log = sent_log if sent_log is not None else []
    clock = t0 or dt.datetime(2027, 2, 10, 20, 0)
    window = [ts(r["sent_utc"]) for r in sent_log]
    for i, m in enumerate(todo):
        if stop_after is not None and i >= stop_after:
            break
        window = [w for w in window if w > clock - dt.timedelta(hours=24)]
        if len(window) >= daily_cap:
            clock = min(window) + dt.timedelta(hours=24, seconds=1)   # wait until the oldest send drops out
            window = [w for w in window if w > clock - dt.timedelta(hours=24)]
        sent_log.append({"internet_message_id": m["internet_message_id"], "message_id": m["message_id"],
                         "received_utc": m["received_utc"], "sent_utc": clock.strftime("%Y-%m-%dT%H:%M:%SZ")})
        window.append(clock)
        m["categories"] = (m["categories"] + ";" + CATEGORY).strip(";")   # what "Assign a category" does
        clock += dt.timedelta(seconds=pace)
    return sent_log


def reconcile(sent_log, live, start, end):
    ids = [r["internet_message_id"] for r in sent_log]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    outside = [r for r in sent_log if not (start <= ts(r["received_utc"]) < end)]
    overlap = sorted(set(ids) & live)
    return {"sent": len(ids), "duplicates": dupes, "outside_window": outside, "also_sent_by_live_flow": overlap}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["plan", "simulate", "reconcile", "all"])
    ap.add_argument("--pace", type=int, default=3)
    ap.add_argument("--daily-cap", type=int, default=4000)
    ap.add_argument("--stop-after", type=int, default=25, help="simulate an interruption after N sends")
    a = ap.parse_args()
    inbox, live, win = load()
    start, end = ts(win["window_start_utc"]), ts(win["window_end_utc"])
    OUT.mkdir(exist_ok=True)

    todo, per_day = plan(inbox, live, start, end)
    if a.command in ("plan", "all"):
        mins = len(todo) * a.pace / 60
        lines = [f"# RELAY plan", "", f"Window (UTC): {win['window_start_utc']} → {win['window_end_utc']}",
                 f"Forward to: {win['forward_to']} · first test goes to {win['test_to']} only", "",
                 "| Day (UTC) | To forward |", "|---|---|"] + [f"| {d} | {c} |" for d, c in per_day] + [
                 "", f"**Total:** {len(todo)} messages · about {mins:.0f} minutes at one every {a.pace} s · "
                 f"about {len(todo) * ACTIONS_PER_MESSAGE + len(per_day) * 3} flow actions."]
        (OUT / "plan.md").write_text("\n".join(lines) + "\n")
        print("\n".join(lines))
    if a.command in ("simulate", "all"):
        log = simulate(todo, a.pace, a.daily_cap, stop_after=a.stop_after)
        print(f"\nRun 1 stopped after {len(log)} sends (simulated interruption).")
        todo2, _ = plan(inbox, live, start, end, already_sent={r['internet_message_id'] for r in log})
        log = simulate(todo2, a.pace, a.daily_cap, sent_log=log, t0=dt.datetime(2027, 2, 10, 21, 0))
        print(f"Run 2 resumed and finished: {len(log)} sends in total.")
        with open(OUT / "send-log.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(log[0].keys())); w.writeheader(); w.writerows(log)
    if a.command in ("reconcile", "all"):
        with open(OUT / "send-log.csv") as f:
            log = list(csv.DictReader(f))
        r = reconcile(log, live, start, end)
        txt = (f"# RELAY reconciliation\n\n- Sent: {r['sent']}\n- Expected: {len(todo)}\n"
               f"- Duplicates: {len(r['duplicates'])}\n- Outside the window: {len(r['outside_window'])}\n"
               f"- Also forwarded by the live flow: {len(r['also_sent_by_live_flow'])}\n\n"
               + ("**Result: clean.**\n" if r['sent'] == len(todo) and not (r['duplicates'] or r['outside_window'] or r['also_sent_by_live_flow'])
                  else "**Result: check the lists above before telling anyone it's done.**\n"))
        (OUT / "reconciliation.md").write_text(txt)
        print("\n" + txt)


if __name__ == "__main__":
    main()
