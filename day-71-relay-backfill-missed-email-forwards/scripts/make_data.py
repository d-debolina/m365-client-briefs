"""Create the fictional sample data for Day 71 RELAY (run once; output is committed).

A shared mailbox (orders@contoso.example) whose forwarding flow was switched off for a few days.
Everything here is invented: senders, subjects, IDs and timestamps.
"""
import csv, datetime as dt, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"
D.mkdir(exist_ok=True)
rnd = random.Random(71)

SENDERS = ["purchasing@fabrikam.example", "ap@northwind.example", "orders@tailspin.example",
           "buyer@wingtip.example", "ops@adventure-works.example", "noreply@litware.example"]
SUBJECTS = ["Purchase order {n}", "Invoice {n}", "Delivery note {n}", "Order change {n}", "Remittance advice {n}"]

# The live flow was off from 2027-02-01 06:40 UTC to 2027-02-04 09:15 UTC (a short stand-in for a 25-day outage).
start = dt.datetime(2027, 1, 31, 0, 0)
end = dt.datetime(2027, 2, 5, 0, 0)
OFF_FROM = dt.datetime(2027, 2, 1, 6, 40)
OFF_TO = dt.datetime(2027, 2, 4, 9, 15)

rows, live = [], []
t, n = start, 0
while t < end:
    t += dt.timedelta(minutes=rnd.randint(20, 75))
    if t >= end:
        break
    n += 1
    imid = f"<{n:05d}.{rnd.randint(1000,9999)}@mail.contoso.example>"
    cats = ""
    # A partial manual attempt before RELAY already forwarded and tagged a few messages on the last outage day.
    if OFF_FROM <= t < OFF_TO and t.date() == dt.date(2027, 2, 4) and n % 3 == 0:
        cats = "RELAY-Sent"
    rows.append({
        "message_id": f"AAMk-demo-{n:05d}",
        "internet_message_id": imid,
        "received_utc": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "from": rnd.choice(SENDERS),
        "subject": rnd.choice(SUBJECTS).format(n=40000 + n),
        "attachments": rnd.choice([0, 1, 1, 2]),
        "categories": cats,
    })
    if not (OFF_FROM <= t < OFF_TO):
        live.append({"internet_message_id": imid, "forwarded_utc": (t + dt.timedelta(seconds=40)).strftime("%Y-%m-%dT%H:%M:%SZ")})

# The same message delivered twice (it happens: a sender re-sends, or a journaling copy). Same Internet message ID.
dup = dict(rows[60]); dup["message_id"] = "AAMk-demo-dup01"
rows.append(dup)
rows.sort(key=lambda r: r["received_utc"])

with open(D / "shared-mailbox-inbox.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with open(D / "live-flow-log.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["internet_message_id", "forwarded_utc"]); w.writeheader(); w.writerows(live)
with open(D / "backfill-window.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["window_start_utc", "window_end_utc", "forward_to", "test_to"])
    w.writerow([OFF_FROM.strftime("%Y-%m-%dT%H:%M:%SZ"), OFF_TO.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "intake@processing.example", "megan.b@contoso.example"])
print(len(rows), "messages,", len(live), "forwarded by the live flow")
