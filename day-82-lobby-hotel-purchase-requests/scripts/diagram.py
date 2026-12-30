"""Draw the Day 82 LOBBY architecture with the shared series helpers."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("sup", b("Supplier"), "user") + n("appr", b("Department approver", "+ GM above threshold"), "user")
    + n("desk", b("Purchasing desk"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("mbx", b("Shared mailbox", "purchasing@"), "m365")
        + n("list", b("Purchase Requests list", "status · reference · MessageId"), "m365")
        + n("cfg", b("Suppliers + Approvers lists", "who approves, thresholds"), "m365")
        + n("lib", b("Purchase Requests library", "Incoming → Approved/yyyy/MM/supplier"), "m365")
        + n("teams", b("Teams channels", "approvals · daily briefing"), "m365")
        + n("ev", b("Events list", "kept by the events team"), "m365"))
    + cluster("pp", "Power Automate (standard connectors)", "pp",
        n("f1", b("LOBBY-1 Intake", "duplicate guard · PDF + supplier check"), "pp")
        + n("f2", b("LOBBY-2 Approve &amp; file", "approval with PDF · reference · move"), "pp")
        + n("f3", b("LOBBY-3 Morning briefing", "07:30 · Flow bot"), "pp")
        + n("f4", b("LOBBY-4 Tables (later)", "every 3 h · HTTP = premium"), "pp"))
    + n("res", b("Reservation system", "API / export, to confirm"), "doc")
    + """  sup -> mbx [label="PDF"]; mbx -> f1; f1 -> lib [label="save"]; f1 -> list [label="create"];
  f1 -> desk [label="needs review", style=dashed]; f1 -> f2 [label="item ID"];
  f2 -> cfg [label="look up"]; f2 -> teams [label="approval"]; teams -> appr;
  f2 -> lib [label="rename + move"]; f2 -> list [label="Approved + PR-yyyy-nnnnn"]; f2 -> desk [label="approved copy"];
  ev -> f3; f3 -> teams [label="post"]; res -> f4 [style=dotted]; f4 -> teams [style=dotted];
""")
render("day-82-lobby-hotel-purchase-requests", "Day 82 · LOBBY — Log, Obtain approval, Book a reference, Brief the team, Yield a handover",
       "Supplier PDFs from a shared mailbox to a tracked, approved and filed purchase request, plus Teams briefings", body)
