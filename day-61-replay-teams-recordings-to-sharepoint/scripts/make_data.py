"""Regenerate fictional sample data for Day 61 REPLAY (Fabrikam Consulting). Standard library only."""
import csv, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; D = ROOT / "data"

rules = [
    # rule_id, field, pattern, meeting_type, site, library, folder_pattern, retention_label
    ("R1", "subject_prefix", "[CLIENT-", "Client meeting", "/sites/ClientDelivery", "Meeting Records", "{client}/{yyyy}-{mm}", "Client records 7y"),
    ("R2", "subject_prefix", "[BOARD]", "Board meeting", "/sites/Leadership", "Board Recordings", "{yyyy}/{mm}", "Board records 10y"),
    ("R3", "subject_prefix", "[TRAIN]", "Training", "/sites/Academy", "Training Library", "{yyyy}", "Training 3y"),
    ("R4", "subject_prefix", "[OPS]", "Operations stand-up", "/sites/Operations", "Stand-ups", "{yyyy}-{mm}", "Operational 1y"),
    ("R5", "organizer_group", "HR", "HR meeting", "/sites/HR", "HR Meeting Records", "{yyyy}/{mm}", "HR records 6y"),
]
with open(D / "routing_rules.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["rule_id", "field", "pattern", "meeting_type", "site", "library", "folder_pattern", "retention_label"]); w.writerows(rules)

people = [("user-01", "Ava Fabrikam", "Delivery"), ("user-02", "Ben Contoso", "Leadership"), ("user-03", "Cleo Northwind", "HR"),
          ("user-04", "Dev Tailspin", "Operations"), ("user-05", "Eve Litware", "Academy")]
with open(D / "organizers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["organizer_id", "name", "group", "email"])
    for i, n, g in people: w.writerow([i, n, g, n.lower().replace(" ", ".") + "@fabrikam-consulting.example"])

recs = [
    ("m01", "user-01", "[CLIENT-ACME] Monthly steering", "2027-02-02T09:00:00Z", True, "scheduled", 380),
    ("m02", "user-01", "[CLIENT-ZEPHYR] Discovery workshop: data", "2027-02-03T13:00:00Z", True, "scheduled", 720),
    ("m03", "user-02", "[BOARD] Q1 board meeting", "2027-02-04T15:00:00Z", True, "scheduled", 900),
    ("m04", "user-05", "[TRAIN] Lists and flows 101", "2027-02-05T10:00:00Z", False, "scheduled", 410),
    ("m05", "user-04", "[OPS] Daily stand-up", "2027-02-08T08:30:00Z", True, "scheduled", 60),
    ("m06", "user-03", "Hiring panel calibration", "2027-02-08T11:00:00Z", True, "scheduled", 300),
    ("m07", "user-04", "Quick sync about invoices", "2027-02-09T16:00:00Z", True, "scheduled", 45),
    ("m08", "user-01", "[CLIENT-ACME] Monthly steering", "2027-02-02T09:00:00Z", True, "scheduled", 380),   # duplicate notification of m01
    ("m09", "user-02", "[BOARD] Remuneration subcommittee", "2027-02-10T15:00:00Z", True, "private_channel", 500),
    ("m10", "user-05", "[TRAIN] Copilot prompts: part 2", "2027-02-11T10:00:00Z", True, "scheduled", 430),
]
out = []
for mid, org, subj, start, tr, kind, mb in recs:
    meeting = "m01" if mid == "m08" else mid
    out.append({"notificationId": f"n-{mid}", "meetingId": f"MSo{meeting}-fictional", "organizerId": org, "subject": subj,
                "startDateTime": start, "meetingKind": kind, "recordingId": f"rec-{meeting}", "sizeMB": mb,
                "transcriptId": f"tr-{meeting}" if tr else None})
(D / "notifications.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

with open(D / "copy_log.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["recordingId", "copiedOn", "targetUrl"])
    w.writerow(["rec-m00", "2027-01-29T10:05:00Z", "/sites/ClientDelivery/Meeting Records/ACME/2027-01/2027-01-29 Kick-off (recording).mp4"])

(D / "transcripts" / "tr-m01.vtt").write_text("""WEBVTT

00:00:01.200 --> 00:00:05.900
<v Ava Fabrikam>Good morning everyone, let's start with the status of the data migration.</v>

00:00:06.100 --> 00:00:09.400
<v Ava Fabrikam>We moved the first two libraries last week.</v>

00:00:10.000 --> 00:00:15.300
<v Sam Acme>Thanks. Our main question is when the finance site moves.</v>

00:00:15.800 --> 00:00:21.000
<v Ava Fabrikam>Action for me: I'll send the finance cut-over date by Friday.</v>

00:00:21.500 --> 00:00:24.000
<v Sam Acme>Perfect, and we'll confirm the freeze window.</v>
""", encoding="utf-8")
(D / "transcripts" / "tr-m03.vtt").write_text("""WEBVTT

00:00:02.000 --> 00:00:06.500
<v Ben Contoso>Welcome to the Q1 board meeting. Minutes from last time are approved.</v>

00:00:07.000 --> 00:00:12.000
<v Ben Contoso>Item two is the budget for the new academy programme.</v>

00:00:12.400 --> 00:00:16.800
<v Ines Board>I support it, subject to a review in six months.</v>
""", encoding="utf-8")
print("data written")
