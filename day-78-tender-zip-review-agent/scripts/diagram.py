import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render
body = (
  n("lib", b("SharePoint: Tenders/Incoming", "tender .zip dropped here"), "m365")
  + cluster("pp", "Power Automate / agent flow", "pp",
      n("ext", b("Extract folder", "+ nested ZIP, one level"), "pp")
      + n("loop", b("Filter IsFolder = false", "Apply to each file · Get file content (Id)"), "pp"))
  + n("od", b("OneDrive: Convert file", "Word / Excel → PDF"), "m365")
  + cluster("cs", "Copilot Studio prompts", "cs",
      n("p1", b("per-document-review", "JSON per file · basic model"), "cs")
      + n("p2", b("tender-summary", "ONE review · standard model"), "cs"))
  + n("man", b("Manifest", "every file: reviewed? why not?"), "doc")
  + n("list", b("Tender reviews list", "summary · manifest · status"), "m365")
  + n("appr", b("Start and wait for an approval"), "pp")
  + n("est", b("Estimator"), "user")
  + n("ol", b("Outlook drafts", "one RFQ per trade · not sent"), "m365")
  + """  lib -> ext [label="file created"]; ext -> loop [label="items"];
  loop -> od [label=".docx / .xlsx", style=dashed];
  loop -> p1 [label="each file"]; p1 -> p2 [label="reviews array"];
  loop -> man [style=dotted]; p2 -> list; man -> list [style=dotted];
  list -> appr; appr -> est [label="approve / reject", dir=both];
  appr -> ol [label="only if approved"];
""")
render("day-78-tender-zip-review-agent", "Day 78 · TENDER — Take in the ZIP, Extract, Note each file, Draft one review, Engage a human, Request quotes",
       "Every file in the ZIP reaches the AI review, and nothing goes to a subcontractor without approval", body)
