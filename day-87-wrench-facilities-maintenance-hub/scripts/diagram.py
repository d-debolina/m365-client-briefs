"""Regenerate architecture.dot/.svg/.png with the series' shared styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("staff", b("Staff member", "phone · scans QR label"), "user")
    + n("tech", b("Technician / contractor"), "user")
    + n("mgr", b("Facilities manager · Finance"), "user")
    + cluster("pp", "Power Platform environment", "pp",
        n("canvas", b("WRENCH mobile app", "canvas · barcode reader"), "pp")
        + n("mda", b("WRENCH hub", "model-driven · Dataverse search"), "pp")
        + n("dv", b("Dataverse", "sites · assets · requests<br/>work orders · projects · budgets · risks"), "pp")
        + n("intake", b("Intake flow", "classify · duplicate check · SLA"), "pp")
        + n("approve", b("Approval flow", "tier by cost &amp; category"), "pp")
        + n("timer", b("Overdue &amp; budget flows", "scheduled"), "pp"))
    + n("ai", b("AI prompt", "category + confidence"), "cs")
    + cluster("m365", "Microsoft 365", "m365",
        n("teams", b("Teams", "approvals · alerts"), "m365")
        + n("pbi", b("Power BI", "work · budget · cash flow · risk"), "m365"))
    + n("qr", b("qr-labels.csv", "printed asset labels"), "doc")
    + """  qr -> staff [style=dotted];
  staff -> canvas [label="scan + photo"]; canvas -> dv [label="new request"];
  dv -> intake; intake -> ai [label="description"]; ai -> intake [style=dashed];
  intake -> dv [label="category · duplicate flag"];
  dv -> approve [label="pending approval"]; approve -> teams [label="approve?"]; teams -> mgr [style=dashed];
  approve -> dv [label="work order"]; timer -> teams [label="overdue · budget"];
  tech -> mda [label="update work"]; mda -> dv; mgr -> pbi; dv -> pbi [style=dotted];
"""
)
render("day-87-wrench-facilities-maintenance-hub",
       "Day 87 · WRENCH — Work orders, Requests by QR, Estates, Notifications, Cash flow, Hazards",
       "QR code requests, AI triage, approvals and work orders in one Dataverse facilities hub", body)
