"""Redraw the Day 56 CHASE architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("cp", b("Counterparties", "documents · amendments"), "user")
    + n("ops", b("Operations team"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("mbx", b("Shared mailbox", "trade-ops@ (test mailbox first)"), "m365")
        + n("lib", b("Trade documents library", "PDFs saved first"), "m365")
        + n("lists", b("SharePoint lists", "Trades · Trade documents (unique key)<br/>Document rules · CHASE log"), "m365")
        + n("drafts", b("Drafts folder", "chase emails, never sent"), "m365")
        + n("word", b("Word template", "trade confirmation DRAFT"), "m365")
        + n("teams", b("Teams ops / finance channels", "exception and risk cards"), "m365"))
    + cluster("cs", "Copilot Studio (one solution)", "cs",
        n("f1", b("Agent flow: Log documents", "email trigger · prompt per PDF"), "cs")
        + n("prompt", b("Prompt: extract trade email", "JSON · quote per document · risk flag"), "cs")
        + n("f2", b("Agent flow: Daily chase", "07:00 · overdue per counterparty"), "cs")
        + n("f3", b("Agent flow: Draft confirmation", "Word Online (Business)"), "cs")
        + n("agent", b("CHASE agent", "Teams chat · read + draft only"), "cs"))
    + n("twin", b("chase.py + golden set", "score · classify · checklist · drafts"), "doc")
    + """  cp -> mbx;
  mbx -> f1 [label="new email"];
  f1 -> lib [label="1 save"];
  f1 -> prompt [label="2 read PDF"];
  f1 -> lists [label="3 log / skip duplicate"];
  f1 -> teams [style=dashed, label="low confidence · risk"];
  lists -> f2; f2 -> drafts; f2 -> teams [style=dashed, label="summary"];
  ops -> agent [label="what's outstanding?"];
  agent -> lists [style=dotted, label="knowledge"];
  agent -> f2 [style=dashed]; agent -> f3; f3 -> word;
  drafts -> ops [label="check + send"]; teams -> ops [style=dashed];
  twin -> f1 [style=dotted, label="expected results"];
"""
)

if __name__ == "__main__":
    render("day-56-chase-commodity-desk-automation",
           "Day 56 · CHASE — Capture, Harvest, Assemble, Schedule, Evidence",
           "Trade-document chasing for a commodity desk: log every PDF, draft the chase emails, a person sends", body)
