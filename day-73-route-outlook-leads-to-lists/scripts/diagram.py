"""Draw the Day 73 ROUTE architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("cust", b("Customers", "Dutch or English emails"), "user")
    + n("team", b("Sales team", "sends proposals, reviews flags"), "user")
    + cluster("exo", "Exchange Online · shared mailbox", "m365",
        n("inbox", b("Inbox", "enquiries, confirmations"), "m365")
        + n("sent", b("Sent Items", "MessageCopyForSentAsEnabled"), "m365"))
    + cluster("pp", "Power Platform", "pp",
        n("flowa", b("Flow A: incoming", "concurrency 1"), "pp")
        + n("flowb", b("Flow B: proposals sent", "same steps"), "pp")
        + n("ai", b("Run a prompt", "JSON: intent · date · group size"), "cs"))
    + cluster("sp", "SharePoint · Microsoft Lists", "m365",
        n("seen", b("Verwerkte e-mails", "Message ID unique · thread → lead"), "m365")
        + n("leads", b("Leads", "Nieuw → Offerte verstuurd → Bevestigd"), "m365"))
    + n("kit", b("route.py + tests", "same rules, fictional emails"), "doc")
    + """  cust -> inbox [label="email"]; team -> sent [label="proposal"];
  inbox -> flowa; sent -> flowb;
  flowa -> ai [label="2 · extract"]; flowb -> ai [style=dashed];
  flowa -> seen [label="1 · add Message ID"]; flowb -> seen [style=dashed];
  flowa -> leads [label="3 · create / update"]; flowb -> leads [style=dashed];
  leads -> team [label="Controleren = Ja", style=dashed, constraint=false];
  kit -> leads [style=dotted, label="test the rules first"];
"""
)

render("day-73-route-outlook-leads-to-lists",
       "Day 73 · ROUTE — Read, Organise, Update, Track, Exclude duplicates",
       "Customer enquiries from a shared Outlook mailbox into Microsoft Lists, once per email", body)
