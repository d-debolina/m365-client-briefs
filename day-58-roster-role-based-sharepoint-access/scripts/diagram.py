"""Redraw the Day 58 ROSTER architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("hr", b("HR", "joiner · mover · leaver"), "user")
    + n("own", b("Site owners", "approve waves · quarterly review"), "user")
    + n("staff", b("Staff", "office + remote"), "user")
    + cluster("pp", "Power Platform", "pp",
        n("jml", b("Joiner/leaver flow", "HR list item → add/remove<br/>role groups"), "pp"))
    + cluster("entra", "Microsoft Entra ID", "azure",
        n("groups", b("Role groups", "ROSTER-Intake-Members …<br/>assigned or dynamic (P1)"), "azure"))
    + cluster("m365", "Microsoft 365 · SharePoint", "m365",
        n("onb", b("Staff Onboarding list", "HR site"), "m365")
        + n("hub", b("Home hub + Policies", "All staff: Read"), "m365")
        + n("dept", b("Department sites", "Intake · Billing · ClinicalOps<br/>HR · Management"), "m365")
        + n("sam", b("SharePoint Advanced Management", "DAG reports · site access review<br/>Restricted access control"), "m365"))
    + n("twin", b("roster.py + CSVs", "audit · plan · jml · provision"), "doc")
    + n("waves", b("change-waves.csv", "approved before each wave"), "doc")
    + """  hr -> onb [label="new row"]; onb -> jml; jml -> groups [label="membership"];
  groups -> dept [label="grant by group, never by person"]; groups -> hub;
  staff -> hub [label="navigation"]; hub -> dept [style=dashed];
  sam -> dept [label="who has access?", style=dotted]; sam -> own [label="review"];
  twin -> waves; waves -> own [label="sign-off"]; own -> dept [style=dashed, label="owners"];
"""
)

if __name__ == "__main__":
    render("day-58-roster-role-based-sharepoint-access",
           "Day 58 · ROSTER — Roles, Owners, Sites, Trimmed sharing, Entry &amp; exit, Reviews",
           "From folder-by-folder sharing to role-based access in a healthcare SharePoint tenant", body)
