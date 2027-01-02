"""Regenerate architecture.dot/.svg/.png with the series' shared styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("sup", b("Supplier", "emails a PDF invoice"), "user")
    + n("ap", b("AP reviewer"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("mail", b("AP shared mailbox", "Outlook"), "m365")
        + n("teams", b("Teams channel", "exception card"), "m365"))
    + cluster("pp", "Power Platform environment", "pp",
        n("flow", b("SIEVE – Check invoice", "automated cloud flow"), "pp")
        + n("refs", b("Reference lists", "suppliers · POs · tax rates"), "pp")
        + n("inv", b("Dataverse", "sv_invoice · sv_exception"), "pp")
        + n("app", b("SIEVE review", "model-driven app"), "pp"))
    + n("ai", b("AI Builder invoice model", "fields + confidence"), "cs")
    + n("rules", b("rules.json", "2% tolerance · 0.8 confidence"), "doc")
    + """  sup -> mail [label="PDF"]; mail -> flow [label="new email"];
  flow -> ai [label="file"]; ai -> flow [label="extracted fields", style=dashed];
  flow -> refs [label="look up"]; rules -> flow [style=dotted];
  flow -> inv [label="invoice + exceptions"];
  flow -> teams [label="only exceptions"]; teams -> ap; ap -> app [label="fix · approve · reject"]; app -> inv;
"""
)
render("day-88-sieve-invoice-exceptions-poc",
       "Day 88 · SIEVE — Scan, Identify, Evaluate, Verify, Escalate",
       "Read supplier invoices with AI, check them against reference lists, send only exceptions to a person", body)
