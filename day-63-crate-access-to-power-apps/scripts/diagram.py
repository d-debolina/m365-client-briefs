"""Redraw the Day 63 CRATE architecture with the shared series styling. Run from the repo root or the day folder."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("office", b("Order desk", "back office"), "user")
    + n("ware", b("Warehouse", "shipping queue"), "user")
    + cluster("old", "Before: Access (read-only after cut-over)", "doc",
        n("accdb", b("FabrikamOrders.accdb", "5 tables · 4 queries · 7 VBA rules"), "doc")
        + n("crate", b("crate.py pre-flight", "types · rules · data checks"), "doc"))
    + cluster("pp", "Power Platform environment (managed)", "pp",
        n("dv", b("Dataverse", "Customer · Product · Order<br/>Order line · Shipment<br/>alternate keys · ORD-{SEQNUM:6}"), "pp")
        + n("mda", b("Model-driven app", "customers · products · orders"), "pp")
        + n("cp", b("Custom page", "fast order entry (Power Fx)"), "pp")
        + n("br", b("Business rules", "status transitions"), "pp")
        + n("flow", b("Cloud flows", "on Shipped · nightly cancel"), "pp")
        + n("df", b("Dataflow / CSV import", "upsert on alternate keys"), "pp"))
    + cluster("m365", "Microsoft 365", "m365",
        n("word", b("Word template", "packing slip (premium action)"), "m365")
        + n("sp", b("SharePoint", "packing slip PDFs"), "m365"))
    + n("bi", b("Power BI", "monthly sales (was crosstab)"), "doc")
    + """  accdb -> crate [label="export schema + CSV"];
  crate -> df [label="clean load files"]; df -> dv;
  office -> mda; office -> cp; mda -> dv; cp -> dv [label="credit-limit check"];
  br -> dv [style=dotted]; dv -> flow [label="Status = Shipped"]; ware -> mda [label="ship"];
  flow -> word; word -> sp; dv -> bi [style=dotted];
"""
)

if __name__ == "__main__":
    render("day-63-crate-access-to-power-apps", "Day 63 · CRATE — Catalogue, Rebuild, Apps, Transfer, Exit",
           "Replacing an Access order database with Dataverse, a model-driven app and a custom page", body)
