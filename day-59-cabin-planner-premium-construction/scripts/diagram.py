"""Redraw the Day 59 CABIN architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("pm", b("Project manager", "Planner Plan 1 · only schedule editor"), "user")
    + n("crew", b("Site team", "Teams · % complete"), "user")
    + n("ext", b("Owners, trades, architect", "Gmail and other email"), "user")
    + cluster("pp", "Power Platform (default environment)", "pp",
        n("plan", b("Premium plans", "Lakeview · Pinecrest<br/>Timeline · dependencies · milestones"), "pp")
        + n("dv", b("Dataverse", "Project Task table (read only)"), "pp")
        + n("flows", b("Flows", "daily reminders · weekly status<br/>decision follow-up · CSV backup"), "pp"))
    + cluster("m365", "Microsoft 365", "m365",
        n("teams", b("Teams", "one team per build · plan tab"), "m365")
        + n("sp", b("SharePoint", "library + Decisions / Delays /<br/>Participants lists"), "m365")
        + n("mail", b("Shared mailbox", "email to external people"), "m365"))
    + n("agent", b("Phase 2: Copilot Studio agent", "reads tasks, decisions, delays"), "cs")
    + n("twin", b("cabin.py + CSVs", "schedule · delay · reminders · weekly"), "doc")
    + """  pm -> plan [label="maintains"]; plan -> dv [label="stored in"];
  crew -> teams; teams -> plan [label="tab", style=dashed];
  dv -> flows [label="List rows"]; sp -> flows [label="decisions"];
  flows -> teams [label="cards"]; flows -> mail; mail -> ext [label="reminders, weekly"];
  ext -> sp [label="guest: drawings + decisions folders", style=dashed];
  flows -> sp [label="weekly CSV backup", style=dotted];
  agent -> dv [style=dashed]; agent -> sp [style=dashed];
  twin -> flows [style=dotted, label="expected output"];
"""
)

if __name__ == "__main__":
    render("day-59-cabin-planner-premium-construction",
           "Day 59 · CABIN — Critical path, Alerts, Binders, Invited guests, Next-phase agents",
           "Planner Premium for two cottage builds: one Timeline, automated nudges, ready for an agent", body)
