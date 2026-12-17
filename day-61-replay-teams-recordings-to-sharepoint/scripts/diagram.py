"""Redraw the Day 61 REPLAY architecture with the shared series styling (tools/diagrams.py)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from diagrams import n, b, cluster, render

body = (
    n("org", b("Meeting organisers", "subject prefix: [CLIENT-ACME] · [BOARD] …"), "user")
    + n("team", b("Records owner", "triage channel · rules list"), "user")
    + cluster("m365", "Microsoft 365", "m365",
        n("teamsm", b("Teams meeting", "record + transcribe"), "m365")
        + n("od", b("Organiser's OneDrive", "Recordings · expires in 120 days"), "m365")
        + n("rules", b("Routing Rules + Copy Log lists", "prefix / organiser group → site, library, folder"), "m365")
        + n("libs", b("Target libraries", "Client · Board · Academy · Ops · HR<br/>mp4 + .vtt · retention label"), "m365")
        + n("triage", b("Teams triage channel", "no rule · private channel"), "m365"))
    + cluster("az", "Microsoft Graph + Entra ID", "azure",
        n("app", b("App registration", "OnlineMeetingRecording/Transcript.Read.All<br/>+ application access policy"), "azure")
        + n("sub", b("Change notifications", "users/{id}/onlineMeetings/getAllRecordings<br/>getAllTranscripts"), "azure"))
    + cluster("pp", "Power Platform", "pp",
        n("flow", b("REPLAY flow", "route · dedupe · copy · label · log<br/>(HTTP = premium)"), "pp"))
    + cluster("pv", "Microsoft Purview", "cs",
        n("ret", b("Retention labels", "per library · board 10y, client 7y"), "cs"))
    + n("twin", b("replay.py", "routing rules · safe names · vtt → md"), "doc")
    + """  org -> teamsm [label="records"]; teamsm -> od [label="mp4 + transcript"];
  od -> sub [label="available", style=dashed]; sub -> flow [label="notification"];
  flow -> app [label="get content", dir=both]; app -> od [style=dotted];
  flow -> rules [label="match + dedupe", dir=both]; flow -> libs [label="copy"]; flow -> triage [label="no match", style=dashed];
  triage -> team; team -> rules [label="maintains", style=dashed]; ret -> libs [style=dotted];
  twin -> rules [label="test the rules", style=dotted];
"""
)

if __name__ == "__main__":
    render("day-61-replay-teams-recordings-to-sharepoint",
           "Day 61 · REPLAY — Route, Export, Place, Label, Audit, Yield",
           "Teams meeting recordings and transcripts copied to the right SharePoint library by meeting type", body)
