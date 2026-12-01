"""Draws architecture.dot/.svg/.png for Day 38 ATTIC with the series helpers in tools/diagrams.py."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("ext", b("External senders", "info@ · due-diligence@ · fund-x@"), "user")
    + n("db", b("Internal finance database", "writes calendar events"), "user")
    + cluster("old", "Today: Exchange Online public folders", "m365",
        n("pf", b("Public folder tree", "20+ years · custom roles"), "m365")
        + n("ews", b("EWS", "fully off 1 Apr 2027"), "m365"))
    + n("inv", b("Inventory + decision matrix", "Get-PublicFolderInventory.ps1<br/>classify.py"), "doc")
    + cluster("new", "Target: supported Microsoft 365 places", "m365",
        n("shmb", b("Shared mailboxes", "same SMTP addresses · inbox rules"), "m365")
        + n("cal", b("Shared mailbox calendar", "Finance calendar"), "m365")
        + n("grp", b("Microsoft 365 Groups", "batch migration · owners / members"), "m365")
        + n("spo", b("SharePoint libraries", "client trees · partial access"), "m365"))
    + cluster("gov", "Governance", "azure",
        n("gapi", b("Microsoft Graph", "RBAC for Applications · one mailbox"), "azure")
        + n("pv", b("Purview retention", "+ third-party archive"), "azure"))
    + n("lock", b("Old folders locked", "Reviewer · searchable"), "doc")
    + """  pf -> inv [label="export"];
  inv -> shmb [label="mail-enabled"]; inv -> grp [label="simple teams"]; inv -> spo [label="partial access"]; inv -> cal [label="calendars"];
  ext -> shmb [label="same address"];
  db -> ews [style=dashed, label="before"]; ews -> pf [style=dashed];
  db -> gapi [label="after"]; gapi -> cal;
  shmb -> pv [style=dotted]; grp -> pv [style=dotted]; spo -> pv [style=dotted];
  pf -> lock [label="after cutover"];
"""
)

render("day-38-attic-public-folders-ews-exit",
       "Day 38 · ATTIC — Audit, Target, Transfer, Inherit, Close",
       "Leaving Exchange Online public folders before EWS switches off, without losing an address, a permission or a record",
       body)
