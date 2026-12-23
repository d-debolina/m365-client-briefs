"""Draw the Day 69 PANEL architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("int", b("Interviewers"), "user")
    + n("hm", b("Hiring manager"), "user")
    + n("hr", b("HR team"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("form", b("Microsoft Forms", "group form · pre-filled interview ID"), "m365")
        + n("ilist", b("Interviews list", "who sat on which panel · status"), "m365")
        + n("flist", b("InterviewFeedback list", "unique permissions"), "m365")
        + n("teams", b("Teams", "reminder cards · HR channel"), "m365")
        + n("lib", b("HR library", "summary per candidate"), "m365"))
    + cluster("pp", "Power Automate (solution: PANEL)", "pp",
        n("f1", b("Flow 1 · Capture", "new Forms response"), "pp")
        + n("f2", b("Flow 2 · Nudge", "hourly · 24 h / 48 h / 72 h"), "pp")
        + n("f3", b("Flow 3 · Consolidate", "child flow"), "pp"))
    + n("kit", b("panel.py", "test the rules first"), "doc")
    + """  hr -> ilist [label="add panel"];
  int -> form [label="scores + evidence"]; form -> f1; f1 -> flist; f1 -> ilist [label="Received"];
  f1 -> f3 [label="panel complete"]; f3 -> flist [style=dashed]; f3 -> lib; f3 -> hm [label="one summary"];
  ilist -> f2 [label="still Waiting"]; f2 -> teams; teams -> int [label="nudge", style=dashed];
  teams -> hr [label="escalation", style=dashed];
  kit -> f2 [style=dotted, label="same rules"];
"""
)

render("day-69-panel-hr-interview-feedback",
       "Day 69 · PANEL — Prompt, Assemble, Nudge, Evaluate, Log",
       "Interview feedback in Microsoft Forms, stored in SharePoint, nudged in Teams, one summary per candidate", body)
