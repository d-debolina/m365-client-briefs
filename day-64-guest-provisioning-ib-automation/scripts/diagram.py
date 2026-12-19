"""Redraw the Day 64 GUEST architecture with the shared series styling."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("req", b("Requester / sponsor", "fills the request form"), "user")
    + n("sec", b("Security team", "domain rules · site approvals"), "user")
    + cluster("cfg", "Config site (SharePoint lists)", "m365",
        n("lists", b("Guest Requests · Domain Rules", "Site Authorisations · Automation Log"), "m365"))
    + cluster("az", "Azure Automation (managed identity)", "azure",
        n("rb1", b("Runbook 1 · every 15 min", "validate · de-dup · invite · GAL"), "azure")
        + n("rb2", b("Runbook 2 · hourly", "new Teams: Implicit → Open"), "azure"))
    + cluster("tgt", "What the runbooks change", "m365",
        n("mgraph", b("Microsoft Graph", "POST /invitations · groups delta"), "azure")
        + n("exo", b("Exchange Online", "guest GAL · group IB mode"), "m365")
        + n("spo", b("Team sites", "IB mode · people picker · sharing"), "m365")
        + n("allow", b("Entra allow list", "new domain → admin (beta API)"), "azure"))
    + n("twin", b("guest.py offline twin", "same rules · sample data · tests"), "doc")
    + """  req -> lists [label="request"]; sec -> lists [label="rules"];
  lists -> rb1 [label="Pending"]; lists -> rb2 [label="authorised sites"];
  rb1 -> mgraph [label="invite"]; rb1 -> exo [label="Set-MailUser"]; rb1 -> allow [style=dotted];
  mgraph -> rb2 [label="delta", constraint=false, style=dashed];
  rb2 -> exo [label="Set-UnifiedGroup"]; rb2 -> spo [label="Set-SPOSite"];
  twin -> rb1 [style=dotted, label="same rules"];
  {rank=same; req; sec; twin;}
"""
)

if __name__ == "__main__":
    render("day-64-guest-provisioning-ib-automation", "Day 64 · GUEST — Governed, Unattended, Entra-invited, Segmented, Tested",
           "Two unattended Microsoft 365 automations: guest provisioning and Information Barriers alignment", body)
