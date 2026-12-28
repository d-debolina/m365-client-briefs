"""Draw the Day 80 SCRIBE architecture with the shared series helpers."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("emp", b("Employee", "signed in with Entra ID"), "user")
    + cluster("cs", "Copilot Studio", "cs",
        n("agent", b("SCRIBE agent", "16 questions · review · confirm"), "cs")
        + n("f1", b("Agent flow: Get my assessment", "uses User.PrincipalName"), "cs")
        + n("f2", b("Agent flow: Save answers", "assignment · status · value checks"), "cs"))
    + cluster("m365", "Microsoft 365", "m365",
        n("list", b("Assessment Assignments list", "assignee · workbook · status"), "m365")
        + n("os", b("Office Script SaveAnswers", "Run script from SharePoint library"), "m365")
        + n("xl", b("Employee's workbook copy", "Business Input · formulas untouched"), "m365"))
    + n("owner", b("Assessment owner", "reopens submitted workbooks"), "user")
    + n("repo", b("Repo: template, questions, rules model", "4 demo scenarios · 6 tests"), "doc")
    + """  emp -> agent [label="chat in Teams / Copilot"];
  agent -> f1 [label="who am I?"]; f1 -> list;
  agent -> f2 [label="after 'Save to my assessment'"]; f2 -> list [label="check + log"];
  f2 -> os [label="answers JSON"]; os -> xl [label="write mapped cells"];
  f2 -> agent [label="link · readiness · tier", style=dashed];
  owner -> list [label="Status", style=dashed]; repo -> xl [style=dotted, label="template"];
""")
render("day-80-scribe-excel-assessment-agent", "Day 80 · SCRIBE — Signed-in, Check assignment, Record, Inspect, Block, Explain",
       "A Copilot Studio agent that interviews employees and saves confirmed answers into their own Excel workbook", body)
