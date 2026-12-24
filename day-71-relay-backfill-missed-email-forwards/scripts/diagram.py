"""Draw the Day 71 RELAY architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("ops", b("Ops lead", "runs it once, by hand"), "user")
    + n("ext", b("External processing address", "same as the live flow"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("mbx", b("Shared mailbox Inbox", "8,200 missed messages"), "m365")
        + n("cat", b("Outlook category", "RELAY-Sent"), "m365")
        + n("me", b("Your own inbox", "test mode: 1 message"), "m365"))
    + cluster("pp", "Power Automate", "pp",
        n("live", b("Live flow", "new email → forward (untouched)"), "pp")
        + n("relay", b("RELAY (instant flow)", "copy · manual trigger"), "pp")
        + n("day", b("Day loop", "newest day first"), "pp")
        + n("each", b("Apply to each", "concurrency 1 · 3 s delay · daily cap"), "pp"))
    + n("kit", b("relay.py", "plan · simulate · reconcile"), "doc")
    + """  live -> ext [label="new mail only", style=dashed];
  ops -> relay [label="window + TestMode"]; relay -> day;
  day -> mbx [label="Get emails (V3) · search one day"]; mbx -> day [style=dashed, label="≤ 1,000"];
  day -> each [label="Filter array: in window, not tagged"];
  each -> ext [label="Forward an email (V2)"]; each -> me [label="test", style=dotted];
  each -> cat [label="tag after send"]; cat -> day [style=dotted, label="skip on re-run"];
  kit -> relay [style=dotted, label="same rules"];
"""
)

render("day-71-relay-backfill-missed-email-forwards",
       "Day 71 · RELAY — Retrieve, Exclude, Limit, Audit, Yield",
       "Re-forward emails a flow missed during an outage: once each, inside the window, at a safe pace", body)
