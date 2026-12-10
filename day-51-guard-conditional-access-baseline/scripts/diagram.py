"""Draw the Day 51 GUARD architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("users", b("Staff · admins · guests", "every sign-in"), "user")
    + n("arch", b("Architect", "changes go through the repo"), "user")
    + cluster("kit", "GUARD kit (repo)", "doc",
        n("pol", b("policies/CA000–CA006.json", "Graph shape · group placeholders"), "doc")
        + n("py", b("guard.py", "lint · simulate · plan"), "doc")
        + n("rep", b("impact-report.md · rollout-plan.md", "who would break, in which wave"), "doc"))
    + cluster("ps", "Microsoft Graph PowerShell", "azure",
        n("dep", b("deploy.ps1", "backup → create / update · report-only"), "azure")
        + n("wi", b("whatif.ps1", "Test-MgIdentityConditionalAccess"), "azure"))
    + cluster("entra", "Microsoft Entra ID (P1)", "m365",
        n("ca", b("Conditional Access", "report-only → on, wave by wave"), "m365")
        + n("bg", b("2 emergency access accounts", "excluded from every policy"), "m365")
        + n("logs", b("Sign-in logs", "Report-only tab · workbook"), "m365")
        + n("mm", b("Microsoft-managed + Baseline security mode policies", "review, don't duplicate"), "m365"))
    + n("apps", b("Microsoft 365 · Azure · SaaS apps", "Exchange · SharePoint · Teams · admin portals"), "m365")
    + """  arch -> pol [label="pull request"]; pol -> py; py -> rep;
  pol -> dep [label="approved"]; dep -> ca [label="Graph API"];
  users -> ca [label="sign in"]; ca -> apps [label="grant / block"];
  ca -> logs; logs -> arch [label="review a week", style=dashed];
  wi -> ca [label="what if?", style=dotted]; bg -> ca [style=dotted, label="never applied"];
  mm -> ca [style=dotted];
"""
)

render("day-51-guard-conditional-access-baseline",
       "Day 51 · GUARD — Grant, Users, Apps, Report-only, Devices",
       "A Conditional Access baseline kept as code: linted, simulated, deployed report-only, switched on in waves", body)
