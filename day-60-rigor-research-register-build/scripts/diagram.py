"""Redraw the Day 60 RIGOR architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("inv", b("Investigators", "submit · update own projects"), "user")
    + n("office", b("Research office", "review · approve · report"), "user")
    + n("lead", b("Leadership", "read-only dashboards"), "user")
    + n("wb", b("Approved build workbook", "lists · 74 fields · 84 views · roles"), "doc")
    + n("twin", b("rigor.py", "validate → provision.ps1 → UAT script"), "doc")
    + cluster("m365", "Microsoft 365 · SharePoint research site", "m365",
        n("reg", b("Research Register", "74 fields · RES-YYYY-0000"), "m365")
        + n("sup", b("9 supporting registers", "Investigators · Funding · Ethics · Partners<br/>Milestones · Outputs · Risks · Data plans · Amendments"), "m365")
        + n("lib", b("Research Documents", "9 folders · versions on"), "m365")
        + n("err", b("Errors + Status History lists", "every failure, every status change"), "m365")
        + n("teams", b("Teams channel", "approvals · failure alerts"), "m365"))
    + cluster("pp", "Power Platform (standard connectors only)", "pp",
        n("f1", b("F01–F02", "reference numbers · new submission"), "pp")
        + n("f3", b("F03 approval", "office → department lead"), "pp")
        + n("f4", b("F04–F05 reminders", "ethics expiry · milestones"), "pp")
        + n("f8", b("F08 health monitor", "failed runs → Teams"), "pp"))
    + cluster("entra", "Microsoft Entra ID", "azure",
        n("grp", b("Role groups", "admins · officers · investigators<br/>leadership · build (time-limited)"), "azure"))
    + """  wb -> twin [label="read"]; twin -> reg [label="provision (dev first)", style=dashed];
  inv -> reg [label="submit"]; reg -> f1; f1 -> lib [label="project folders"];
  reg -> f3 [label="Under review"]; f3 -> teams; teams -> office;
  f4 -> reg [label="reminders", dir=back]; sup -> reg [label="lookups", dir=back];
  f1 -> err [style=dotted]; f3 -> err [style=dotted]; f4 -> err [style=dotted]; f8 -> teams [label="alerts"];
  grp -> reg [label="SharePoint groups", style=dashed]; lead -> reg [label="read", style=dashed];
"""
)

if __name__ == "__main__":
    render("day-60-rigor-research-register-build",
           "Day 60 · RIGOR — Registers, Integrity, Governance, Orchestrated flows, Release",
           "Building a governed research register on SharePoint Lists from an approved spec, without redesigning it", body)
