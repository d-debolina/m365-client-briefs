"""Draw the Day 52 BRIEF architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("chair", b("Chairman", "Teams · Copilot app (voice input)"), "user")
    + n("cos", b("Chief of Staff", "approves new commitments"), "user")
    + n("owners", b("Department heads", "own the tasks"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("mail", b("Office shared mailbox", "new email"), "m365")
        + n("meet", b("Teams meetings", "transcript (.vtt)"), "m365")
        + n("teams", b("Teams", "approval card · daily briefing"), "m365"))
    + cluster("az", "Azure", "azure",
        n("gnotify", b("Graph change notification", "onlineMeetings/getAllTranscripts"), "azure")
        + n("fn", b("Azure Function", "download transcript"), "azure"))
    + cluster("cs", "Copilot Studio", "cs",
        n("agent", b("BRIEF agent", "event trigger · generative orchestration"), "cs")
        + n("prompt", b("Prompt tool", "extract commitments → JSON"), "cs")
        + n("phone", b("BRIEF by phone (optional)", "basic voice · Teams Phone Agent"), "cs"))
    + cluster("pp", "Power Platform", "pp",
        n("flows", b("Agent flows", "map owner · dedupe · approval · escalate"), "pp")
        + n("dv", b("Dataverse", "commitments · decisions · sources<br/>auditing on"), "pp")
        + n("brief", b("Daily briefing flow", "recurrence 07:30"), "pp"))
    + n("monday", b("monday.com board", "custom connector"), "doc")
    + """  mail -> agent [label="trigger"]; meet -> gnotify -> fn -> agent [label="text"];
  agent -> prompt; agent -> flows [label="tools"];
  flows -> teams [label="approve?"]; teams -> cos [style=dashed]; cos -> flows [label="approved", style=dashed];
  flows -> dv; flows -> monday [label="create item"]; monday -> owners [style=dashed];
  brief -> dv [dir=back, label="read"]; brief -> teams [label="briefing"];
  chair -> agent [label="what's overdue?"]; agent -> dv [label="answers from tables", style=dotted];
  phone -> dv [style=dotted];
"""
)

render("day-52-brief-executive-commitments-agent",
       "Day 52 · BRIEF — Briefings, Responsibilities, Intake, Escalations, Follow-ups",
       "Emails and meeting transcripts in, approved commitments out: Dataverse tracker, monday.com tasks, daily briefing", body)
