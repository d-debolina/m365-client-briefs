"""Draw the Day 54 HAVEN architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("remote", b("Remote staff (3)", "own laptops · Windows App"), "user")
    + n("office", b("Office staff (2)", "existing PCs · Intune"), "user")
    + cluster("entra", "Microsoft Entra ID (P1, in Business Premium)", "m365",
        n("ca01", b("HAVEN-CA01", "remote: Office 365 only from a Cloud PC<br/>(device filter · W365/AVD apps excluded)"), "m365")
        + n("ca02", b("HAVEN-CA02 · CA03 · CA04", "office: compliant PC · MFA · no legacy auth"), "m365"))
    + cluster("w365", "Windows 365 Business + Intune", "azure",
        n("cpc", b("Cloud PCs", "2 × 8 GB · 1 × 4 GB<br/>Office · accounting · tax apps"), "azure")
        + n("pol", b("Intune policy", "no clipboard / drive / printer / USB redirection<br/>screen capture protection · watermark"), "azure")
        + n("rp", b("Restore points", "every 12 h + weekly"), "azure"))
    + cluster("m365", "Microsoft 365", "m365",
        n("sp", b("SharePoint", "Clients · Admin · Accounting files<br/>unmanaged devices: web-only"), "m365")
        + n("purview", b("Purview", "labels · DLP (Exchange, SharePoint, OneDrive)"), "m365")
        + n("exo", b("Exchange Online", "auto-forwarding off"), "m365")
        + n("bk", b("Microsoft 365 Backup", "pay-as-you-go"), "m365"))
    + n("kit", b("HAVEN kit (repo)", "size · check · handover"), "doc")
    + """  remote -> ca01 [label="sign in"]; ca01 -> cpc [label="only way in"];
  office -> ca02 [label="sign in"]; ca02 -> sp [label="OneDrive sync"];
  cpc -> sp [label="same files"]; cpc -> exo;
  pol -> cpc [style=dashed, label="locks"]; rp -> cpc [style=dotted];
  purview -> sp [style=dashed]; purview -> exo [style=dashed];
  bk -> sp [style=dotted]; bk -> exo [style=dotted];
  remote -> sp [label="personal browser: view only", style=dotted];
  kit -> ca01 [style=dotted, label="check config"];
"""
)

render("day-54-haven-cloud-pc-remote-office",
       "Day 54 · HAVEN — Hosted desktops, Access rules, Vaulted files, Exits closed, No-surprise costs",
       "Windows 365 Cloud PCs for remote staff, existing PCs for the office, one set of files, and no way to walk off with them", body)
