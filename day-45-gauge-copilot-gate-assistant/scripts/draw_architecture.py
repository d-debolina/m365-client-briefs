"""Draw the Day 45 GAUGE architecture with the shared series styling (tools/diagrams.py).
Run from the repo root: python day-45-gauge-copilot-gate-assistant/scripts/draw_architecture.py
"""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import n, b, cluster, render  # noqa: E402

body = (
    n("pm", b("Project manager", "Copilot licence, no admin rights"), "user")
    + cluster("m365", "Microsoft 365 (the PM's own data)", "m365",
        n("mail", b("Outlook mail", "sent + received"), "m365")
        + n("teams", b("Teams", "group + 1:1 chats · meetings · transcripts"), "m365")
        + n("sp", b("Project library (SharePoint)", "plan · status · playbook per gate<br/>gate-state.md"), "m365"))
    + cluster("cs", "Microsoft Copilot", "cs",
        n("sched", b("Scheduled prompts", "daily (weekdays) · weekly"), "cs")
        + n("agent", b("GAUGE agent (Agent Builder)", "instructions ≤ 8,000 chars<br/>evidence rules · plays by ID"), "cs")
        + n("chat", b("Copilot chat history", "where each run's answer lands"), "cs"))
    + cluster("repo", "Repo (test kit)", "doc",
        n("gc", b("gate_check.py", "known-good answer"), "doc")
        + n("cbud", b("char_budget.py", "instructions + prompts"), "doc"))
    + """  sched -> agent [label="runs prompt"];
  agent -> mail [label="last 24 h"]; agent -> teams; agent -> sp [label="current gate + criteria"];
  agent -> chat [label="brief / gate report"];
  chat -> pm [label="reads, decides"];
  pm -> sp [label="updates gate-state", style=dashed];
  gc -> chat [label="compare", style=dotted]; cbud -> agent [style=dotted];
"""
)

render("day-45-gauge-copilot-gate-assistant",
       "Day 45 · GAUGE — Gates, Approvals, Updates, Grounded Evidence",
       "A scheduled Copilot agent that briefs a PM daily and checks the next approval gate weekly",
       body)
