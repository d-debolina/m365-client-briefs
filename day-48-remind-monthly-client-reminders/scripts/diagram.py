"""Draw the Day 48 REMIND architecture with the shared series styling (tools/diagrams.py)."""
import pathlib, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from diagrams import b, cluster, n, render  # noqa: E402

body = (
    n("team", b("Client services team", "edits the register"), "user")
    + n("appr", b("Approver", "partner / manager"), "user")
    + n("cli", b("~1,000 clients", "To + CC per client"), "user")
    + cluster("src", "Old mail (moved once)", "doc",
        n("olc", b("Outlook.com accounts", "IMAP + app password"), "doc")
        + n("gm", b("Google-hosted team address", "Google Workspace batch"), "doc"))
    + cluster("m365", "Microsoft 365", "m365",
        n("exo", b("Exchange Online", "5 mailboxes · shared office@ · reminders@"), "m365")
        + n("dns", b("Domain DNS", "MX · SPF · DKIM · DMARC"), "m365")
        + n("xl", b("ClientRegister.xlsx", "Excel table on SharePoint"), "m365")
        + n("lists", b("SharePoint lists", "Templates · Runs · Send Log (unique RunKey)"), "m365")
        + n("teams", b("Teams", "run summary · bounce alerts"), "m365"))
    + cluster("pp", "Power Automate (standard connectors)", "pp",
        n("run", b("Monthly run flow", "filter → preview → approval → send"), "pp")
        + n("ndr", b("Bounce watcher flow", "NDR → Send Log = Bounced"), "pp")
        + n("ap", b("Approvals", "approve before bulk send"), "pp"))
    + cluster("kit", "REMIND kit (repo)", "doc",
        n("py", b("remind.py", "validate · plan · limits check"), "doc"))
    + """  olc -> exo [label="migrate", style=dashed]; gm -> exo [label="migrate", style=dashed];
  team -> xl; xl -> run [label="due clients"]; lists -> run [label="templates · already sent?"];
  run -> ap; ap -> appr [label="preview"]; appr -> ap [label="approve", style=dashed];
  run -> lists [label="claim RunKey, then log"]; run -> exo [label="send as reminders@"];
  exo -> cli [label="30 msg/min"]; dns -> exo [style=dotted];
  exo -> ndr [label="NDRs", style=dashed]; ndr -> lists; run -> teams; ndr -> teams;
  py -> xl [label="checks", style=dotted];
"""
)

render("day-48-remind-monthly-client-reminders",
       "Day 48 · REMIND — Register, Email, Merge, Inspect, Never-twice, Document",
       "One approved run a month: personalised reminders with To + CC, a unique key per email, and a log you can show", body)
