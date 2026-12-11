"""Draw the Day 53 CANOPY architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("eng", b("Engineering team", "collects and tags drawings"), "user")
    + n("cust", b("Customer (guest)", "browses, filters, requests"), "user")
    + cluster("kit", "CANOPY kit (repo)", "doc",
        n("csv", b("designs.csv", "metadata per drawing"), "doc")
        + n("py", b("canopy.py", "check · watermark · flatten"), "doc")
        + n("ps", b("provision.ps1", "PnP: libraries · columns · views"), "doc"))
    + cluster("int", "Internal site (sharing off)", "m365",
        n("orig", b("Carport Designs library", "originals · sealed · client · job no."), "m365")
        + n("req", b("Design Requests list", "status: New → Sealed"), "m365"))
    + cluster("ext", "Customer catalog site (guests, Read)", "m365",
        n("cat", b("Design Catalog library", "watermarked previews only"), "m365")
        + n("views", b("Filtered views", "type · size · wind · snow · region"), "m365"))
    + cluster("pp", "Microsoft Forms + Power Automate (standard)", "pp",
        n("form", b("Request form", "Anyone can respond · no file upload"), "pp")
        + n("flow", b("Request flow", "find original · log · notify"), "pp"))
    + n("teams", b("Teams channel", "new request card"), "m365")
    + n("af", b("Autofill columns (optional)", "AI tags the back catalogue"), "cs")
    + """  eng -> orig [label="upload"]; eng -> csv; csv -> py; orig -> py [label="originals", style=dashed];
  py -> cat [label="previews + safe columns"]; ps -> orig [style=dotted]; ps -> cat [style=dotted];
  cust -> views -> cat; cat -> form [label="Request this design"]; cust -> form [style=dashed];
  form -> flow; flow -> orig [label="look up"]; flow -> req; flow -> teams; teams -> eng [style=dashed];
  af -> orig [style=dotted, label="pay-as-you-go"];
"""
)

render("day-53-canopy-carport-design-catalog",
       "Day 53 · CANOPY — Catalogue, Approvals, Notifications, Originals internal, Previews, Your requests",
       "A searchable SharePoint catalog customers can browse safely: previews outside, originals and sealed drawings inside", body)
