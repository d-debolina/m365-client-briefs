"""Draw the Day 49 PORTER architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("arch", b("Migration architect", "runs PORTER"), "user")
    + n("own", b("Site owners", "sign off each wave"), "user")
    + cluster("src", "Alfresco Content Services (source)", "doc",
        n("alf", b("Alfresco repository", "4 sites · types · aspects · ACLs · versions"), "doc")
        + n("api", b("REST API v1 / CMIS 1.1", "read-only service account"), "doc"))
    + cluster("kit", "PORTER kit (repo)", "doc",
        n("inv", b("alfresco_inventory.csv", "one row per node"), "doc")
        + n("py", b("porter.py", "assess · plan · validate"), "doc")
        + n("maps", b("Mapping files", "content model · authorities"), "doc"))
    + cluster("az", "Transfer", "azure",
        n("pkg", b("Migration packages", "manifest + content · ≈250 items"), "azure")
        + n("blob", b("SharePoint-provided containers", "encrypted · temporary"), "azure"))
    + cluster("m365", "Microsoft 365", "m365",
        n("entra", b("Entra ID", "users · groups · app-only cert"), "m365")
        + n("mig", b("Migration API", "CreateMigrationJob"), "m365")
        + n("spo", b("SharePoint Online", "content types · columns · groups"), "m365"))
    + """  arch -> api [label="crawl"]; alf -> api; api -> inv;
  inv -> py; maps -> py; py -> pkg [label="waves, blockers held back"];
  pkg -> blob; blob -> mig; mig -> spo [label="import wave"];
  entra -> spo [style=dotted, label="principals"];
  spo -> py [label="target manifest", style=dashed]; py -> own [label="evidence per wave"];
  own -> spo [label="open site", style=dashed];
"""
)

render("day-49-porter-alfresco-to-sharepoint",
       "Day 49 · PORTER — Profile, Order, Remap, Transfer, Evidence, Retire",
       "Alfresco to SharePoint Online in waves: find the problems first, keep the metadata, prove every wave", body)
