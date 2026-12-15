"""Redraw the Day 57 NOTARY architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("src", b("Incoming channels", "2 mailboxes · 3 marketplaces<br/>website form · missed-call emails"), "user")
    + n("law", b("Lawyer (after a call)", "iPhone"), "user")
    + n("mbx", b("Outlook mailboxes", "own + shared (no licence)<br/>protected client accounts: never connected"), "m365")
    + cluster("pp", "Power Platform (standard connectors · data policy)", "pp",
        n("f1", b("Intake flow per mailbox", "rules first · duplicate guard"), "pp")
        + n("app", b("Dictate app", "Power Apps mobile<br/>keyboard dictation · 1-tap due"), "pp")
        + n("f2", b("Reminders flow", "07:30 weekdays"), "pp"))
    + cluster("m365", "Microsoft 365 (one private site)", "m365",
        n("rules", b("Intake rules list", "sender / subject → type + due"), "m365")
        + n("desk", b("Desk list", "unique SourceMessageId<br/>views = dashboard"), "m365"))
    + n("ai", b("Optional: prompt", "free-form note → fields<br/>premium + credits"), "cs")
    + n("out", b("Digest + calendar", "Teams · email · deadline events"), "m365")
    + n("me", b("Lawyer", "Windows + iPhone"), "user")
    + n("twin", b("notary.py + test sets", "triage · dictate · digest"), "doc")
    + """  src -> mbx -> f1 [label="new email"];
  f1 -> rules [style=dotted, dir=back, label="rules"];
  f1 -> desk [label="create / skip"];
  law -> app; app -> desk [label="Patch"];
  app -> ai [style=dashed, label="optional"]; ai -> desk [style=dashed];
  desk -> f2 [label="read"]; f2 -> out; out -> me; desk -> me [label="Lists app / Teams tab"];
  twin -> f1 [style=dotted, label="expected results"];
"""
)

if __name__ == "__main__":
    render("day-57-notary-solo-practice-desk",
           "Day 57 · NOTARY — Notice, One list, Talk, Alert, Review, Yet-to-invoice",
           "One desk for a solo practice: every channel becomes a task, dictation after calls, a daily digest", body)
