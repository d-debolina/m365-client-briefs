"""Draw the Day 79 SPEND architecture with the shared series helpers. Run from the repo root or anywhere."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("req", b("Requester"), "user") + n("mgr", b("Manager"), "user") + n("fin", b("Finance"), "user")
    + cluster("pp", "Power Platform (standard connectors)", "pp",
        n("app", b("SPEND canvas app", "new request · my requests · status"), "pp")
        + n("flow", b("Approval flow", "manager → finance · reminders · escalation"), "pp")
        + n("pbi", b("Power BI report", "status · spend by department · approval times"), "pp"))
    + cluster("m365", "Microsoft 365", "m365",
        n("list", b("Purchase Requests list", "item-level permissions"), "m365")
        + n("cfg", b("Departments + Approval Settings", "who approves, thresholds"), "m365")
        + n("teams", b("Teams + Outlook", "approval cards · notifications"), "m365"))
    + n("data", b("Repo: sample data + rules model", "40 requests · 6 tests"), "doc")
    + """  req -> app [label="submit"]; app -> list [label="Patch"];
  list -> flow [label="item created"]; flow -> cfg [label="look up"];
  flow -> teams [label="approval"]; teams -> mgr; teams -> fin;
  flow -> list [label="status + dates"]; flow -> req [label="decision", style=dashed];
  list -> pbi [label="scheduled refresh"]; data -> list [style=dotted, label="import"];
""")
render("day-79-spend-purchase-requests", "Day 79 · SPEND — Submit, Pre-check, Escalate, Notify, Dashboard",
       "Purchase requests on Power Apps + SharePoint, two-step approvals, a Power BI dashboard", body)
