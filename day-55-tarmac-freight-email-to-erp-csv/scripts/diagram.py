"""Redraw the Day 55 TARMAC architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("plat", b("Booking platforms", "2 senders · 2 email layouts"), "user")
    + n("ops", b("Ops operator"), "user")
    + n("erp", b("ERP bulk upload", "25-column CSV"), "doc")
    + cluster("m365", "Microsoft 365", "m365",
        n("mbx", b("Shared mailbox", "air-ops@"), "m365")
        + n("pdf", b("Booking PDFs library", "date-stamped names"), "m365")
        + n("xl", b("Excel table tblErpJobs", "one workbook per day · Text columns"), "m365")
        + n("log", b("TARMAC Log list", "MAWB unique · Queued / Exception"), "m365")
        + n("lk", b("IATA Lookup + Senders lists"), "m365")
        + n("csv", b("ERP-Upload-date.csv", "ERP Upload Queue library"), "m365")
        + n("teams", b("Teams ops channel", "exceptions + PDF link"), "m365"))
    + cluster("pp", "Power Automate (standard connectors)", "pp",
        n("f1", b("Cloud flow: TARMAC", "trigger · archive · Html to text<br/>split/trim · check digit · dedupe"), "pp")
        + n("f2", b("Scheduled flow 17:00", "List rows → Create CSV table"), "pp")
        + n("pad", b("Desktop flow (optional)", "attended upload clicks · Premium"), "pp"))
    + n("twin", b("tarmac.py", "offline twin + expression generator"), "doc")
    + """  plat -> mbx [label="confirmation + PDF"];
  mbx -> f1 [label="concurrency 1"];
  f1 -> pdf [label="1 archive first"];
  lk -> f1 [style=dotted, label="LOCODE · layout"];
  f1 -> log [label="duplicate?"];
  f1 -> xl [label="row if all checks pass"];
  f1 -> teams [style=dashed, label="exception"];
  teams -> ops [style=dashed];
  xl -> f2; f2 -> csv; csv -> ops [label="upload"];
  ops -> erp; csv -> pad [style=dashed]; pad -> erp [style=dashed];
  twin -> f1 [style=dotted, label="expressions"];
"""
)

if __name__ == "__main__":
    render("day-55-tarmac-freight-email-to-erp-csv",
           "Day 55 · TARMAC — Trigger, Archive, Read, Map, Append, CSV",
           "Booking emails to an ERP upload CSV with plain Power Automate expressions, checks before every row", body)
