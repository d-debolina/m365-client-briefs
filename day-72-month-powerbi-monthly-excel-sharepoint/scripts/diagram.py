"""Draw the Day 72 MONTH architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("fin", b("Finance team", "drops one workbook a month"), "user")
    + n("mgr", b("Managers", "view the report"), "user")
    + cluster("m365", "SharePoint Online", "m365",
        n("lib", b("Monthly Sales folder", "Sales_YYYY-MM.xlsx · table 'Sales'"), "m365")
        + n("rules", b("Folder rules", "naming · table · columns"), "m365"))
    + cluster("pbi", "Power BI", "pp",
        n("pq", b("Power Query", "SharePoint.Contents → filter → combine"), "pp")
        + n("model", b("Semantic model", "Month from file name · DAX MoM / YTD"), "pp")
        + n("svc", b("Power BI service", "scheduled refresh · no gateway"), "pp")
        + n("rep", b("Report", "'Data through' card"), "pp"))
    + n("kit", b("month.py", "check · combine · same rules"), "doc")
    + """  fin -> lib [label="save"]; rules -> fin [style=dotted];
  lib -> pq [label="organisational account"]; pq -> model; model -> svc [label="publish"];
  svc -> lib [label="refresh (up to 8×/day on Pro)", style=dashed]; svc -> rep; rep -> mgr;
  kit -> lib [style=dotted, label="check before refresh"];
"""
)

render("day-72-month-powerbi-monthly-excel-sharepoint",
       "Day 72 · MONTH — Monthly files, One folder, No copy-paste, Trends, Hands-free",
       "A Power BI dashboard that picks up each new monthly Excel file from SharePoint on its own", body)
