"""Draw the Day 75 TEMPO architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("team", b("Project leads", "approve · act on tasks"), "user")
    + n("cli", b("Clients &amp; suppliers", "email"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("mbx", b("Coordinator mailbox", "Outlook"), "m365")
        + n("sp", b("Project site", "Projects · Milestones lists"), "m365")
        + n("todo", b("Microsoft To Do", "task per owner"), "m365")
        + n("teams", b("Teams channel", "07:30 daily brief"), "m365"))
    + cluster("cs", "Copilot Studio (standard harness)", "cs",
        n("trg", b("Event triggers", "recurrence · new email · list change"), "cs")
        + n("agent", b("TEMPO agent", "instructions + boundaries"), "cs")
        + n("pol", b("Action policy", "auto · approve · never"), "cs"))
    + cluster("pp", "Power Platform", "pp",
        n("flow", b("Agent flow", "draft → Start and wait for an approval"), "pp")
        + n("air", b("Airtable read (optional)", "HTTP · read-only token"), "pp"))
    + n("kit", b("tempo.py + tests", "same rules, fictional data"), "doc")
    + """  cli -> mbx; mbx -> trg; sp -> trg [label="item changed"]; trg -> agent;
  agent -> pol [label="classify each action"];
  pol -> todo [label="auto"]; pol -> sp [label="auto: RAG · status"]; pol -> teams [label="auto: brief"];
  pol -> flow [label="approve"]; flow -> team [label="Approve / Reject"]; flow -> cli [label="send only if approved", style=dashed];
  pol -> team [label="never → escalate", style=dashed, color="#B91C1C", fontcolor="#B91C1C"];
  air -> agent [style=dashed, label="read"];
  kit -> pol [style=dotted, label="test the boundaries"];
"""
)

render("day-75-tempo-autonomous-project-coordinator",
       "Day 75 · TEMPO — Triggers, Escalations, Milestones, Permissions, Oversight",
       "An autonomous project coordinator on Microsoft 365 that acts alone only inside written boundaries", body)
