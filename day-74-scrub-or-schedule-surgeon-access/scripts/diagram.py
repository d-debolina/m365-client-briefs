"""Draw the Day 74 SCRUB architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("adm", b("OR admins", "own the master workbook"), "user")
    + n("sur", b("Surgeons (×10)", "see own cases only"), "user")
    + n("ana", b("Anesthesiologist", "confirms arrival times"), "user")
    + cluster("od", "OneDrive / SharePoint", "m365",
        n("xl", b("Master workbook", "table ORSchedule"), "m365"))
    + cluster("pp", "Power Automate (standard connectors)", "pp",
        n("f1", b("Flow 1: import", "CaseID key · no deletes"), "pp")
        + n("f2", b("Flow 2: apply update", "who? which field? valid?"), "pp")
        + n("f3", b("Flow 3: daily digest", "optional"), "pp"))
    + cluster("sp", "SharePoint site · private", "m365",
        n("cases", b("OR Cases list", "item-level Read per surgeon"), "m365")
        + n("req", b("Case updates list", "see / edit own requests only"), "m365"))
    + n("kit", b("scrub.py + tests", "same rules, fictional cases"), "doc")
    + """  adm -> xl [label="edit as today"]; xl -> f1 [label="List rows"];
  f1 -> cases [label="create / update · grant / stop sharing"];
  sur -> cases [label="read", style=dashed]; ana -> cases [label="read", style=dashed];
  sur -> req [label="duration · arrival"]; ana -> req [label="confirmed arrival"];
  req -> f2 [label="item created"]; f2 -> cases [label="write one column"];
  f2 -> req [label="Applied / Rejected", style=dashed];
  cases -> f3 [style=dashed]; f3 -> sur [label="tomorrow's list", style=dashed];
  kit -> f2 [style=dotted, label="test the rules"];
"""
)

render("day-74-scrub-or-schedule-surgeon-access",
       "Day 74 · SCRUB — Split by surgeon, Control access, Restrict edits, Update the master, Block duplicates",
       "One master OR schedule, ten surgeons who only see their cases and can change only two fields", body)
