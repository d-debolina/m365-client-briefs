"""Draws architecture.dot/.svg/.png for Day 37 CLERK with the series helpers in tools/diagrams.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("up", b("Staff", "upload / email / scan"), "user")
    + n("own", b("Document owner", "fills the gaps in Teams"), "user")
    + cluster("sp", "SharePoint Online (Records site)", "m365",
        n("intake", b("Intake library", "content type · IntakeStatus"), "m365")
        + n("rules", b("CLERK Routing list", "doc type → library + required columns"), "m365")
        + n("dest", b("Destination libraries", "Finance · Legal · HR"), "m365")
        + n("log", b("CLERK Log list", "who · what · where · when"), "m365"))
    + cluster("ai", "AI extraction (pick one)", "cs",
        n("auto", b("Autofill columns", "Copilot in SharePoint"), "cs")
        + n("prompt", b("Run a prompt", "JSON output · null if unsure"), "cs"))
    + cluster("pp", "Copilot Studio + Power Automate", "pp",
        n("check", b("Check & route flow", "required columns · duplicates"), "pp")
        + n("move", b("File flow", "Move file · keep versions"), "pp")
        + n("agent", b("CLERK agent", "Teams · end-user auth"), "cs"))
    + n("repo", b("Repo", "routing-rules.csv · route.py<br/>extraction prompt · tests"), "doc")
    + """  up -> intake [label="new file"];
  intake -> auto [label="on upload"]; intake -> prompt [style=dashed];
  auto -> intake [label="metadata"]; prompt -> intake [style=dashed];
  intake -> check; rules -> check [style=dotted];
  check -> agent [label="Needs info"]; agent -> own [label="asks only missing fields", dir=both];
  agent -> intake [label="update properties"];
  check -> move [label="Ready"]; move -> dest; move -> log;
  repo -> check [style=dotted];
"""
)

render("day-37-clerk-metadata-filing-agent",
       "Day 37 · CLERK — Classify, Label, Extract, Route, Keep",
       "AI fills SharePoint metadata, a human fills the gaps, rules decide where the file goes",
       body)
