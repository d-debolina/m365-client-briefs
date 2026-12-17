"""Day 61 REPLAY – offline twin of the routing logic that copies Teams meeting recordings and transcripts to SharePoint.

    python scripts/replay.py route   # notifications → out/copy-plan.csv + out/triage.csv
    python scripts/replay.py vtt     # transcripts (.vtt) → readable out/transcripts/*.md (speakers merged)
    python scripts/replay.py all
Standard library only. In production the same rules run in a Power Automate flow (see docs/flow-build.md)."""
import csv, json, pathlib, re, sys
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
BAD = re.compile(r'[~"#%&*:<>?/\\{|}]')          # characters SharePoint/OneDrive file names can't contain

def rows(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def safe_name(text, limit=80):
    text = re.sub(r"^\[[^\]]+\]\s*", "", text)      # drop the routing prefix from the file name
    text = BAD.sub("-", text).strip(" .")
    return re.sub(r"\s+", " ", text)[:limit].rstrip(" .-")

def match(n, rules, groups):
    for r in rules:
        if r["field"] == "subject_prefix" and n["subject"].upper().startswith(r["pattern"].upper()):
            return r
        if r["field"] == "organizer_group" and groups.get(n["organizerId"]) == r["pattern"]:
            return r
    return None

def plan(notifications=None):
    rules = rows("routing_rules.csv")
    groups = {o["organizer_id"]: o["group"] for o in rows("organizers.csv")}
    done = {r["recordingId"] for r in rows("copy_log.csv")}
    notifications = notifications if notifications is not None else json.loads((DATA / "notifications.json").read_text(encoding="utf-8"))
    copies, triage, seen = [], [], set()
    for n in notifications:
        rid = n["recordingId"]
        if rid in done or rid in seen:
            triage.append({**_t(n), "reason": "duplicate notification – already copied (idempotency check on recordingId)", "action": "ignore"}); continue
        if n.get("meetingKind") == "private_channel":
            triage.append({**_t(n), "reason": "private channel meeting – the per-user getAllRecordings subscription doesn't cover it", "action": "owner files it manually"}); continue
        r = match(n, rules, groups)
        if not r:
            triage.append({**_t(n), "reason": "no routing rule matched", "action": "post to Teams triage channel; organiser picks a type"}); continue
        seen.add(rid)
        dt = datetime.fromisoformat(n["startDateTime"].replace("Z", "+00:00"))
        client = (re.match(r"\[CLIENT-([A-Z0-9]+)\]", n["subject"].upper()) or [None, ""])[1]
        folder = r["folder_pattern"].format(yyyy=dt.strftime("%Y"), mm=dt.strftime("%m"), client=client)
        stem = f"{dt:%Y-%m-%d} {safe_name(n['subject'])}"
        base = f"{r['site']}/{r['library']}/{folder}"
        copies.append({"recordingId": rid, "meetingType": r["meeting_type"], "rule": r["rule_id"], "targetFolder": base,
                       "recordingFile": f"{stem} (recording).mp4", "transcriptFile": f"{stem} (transcript).vtt" if n.get("transcriptId") else "",
                       "transcriptNote": "" if n.get("transcriptId") else "no transcript – transcription was off",
                       "sizeMB": n["sizeMB"], "retentionLabel": r["retention_label"]})
    return copies, triage

def _t(n):
    return {"recordingId": n["recordingId"], "subject": n["subject"], "organizerId": n["organizerId"]}

def vtt_to_md(text):
    """Merge consecutive lines by the same speaker; keep the first timestamp of each turn."""
    turns, cur = [], None
    for block in re.split(r"\n\s*\n", text.strip()):
        m = re.search(r"(\d\d:\d\d:\d\d)\.\d+ -->.*\n<v ([^>]+)>(.*?)(</v>)?$", block, re.S)
        if not m: continue
        ts, who, said = m.group(1), m.group(2).strip(), m.group(3).strip()
        if cur and cur[1] == who: cur[2] += " " + said
        else: cur = [ts, who, said]; turns.append(cur)
    return "\n".join(f"**{who}** ({ts}): {said}\n" for ts, who, said in turns)

def write_all():
    OUT.mkdir(exist_ok=True)
    copies, triage = plan()
    for name, data in (("copy-plan.csv", copies), ("triage.csv", triage)):
        with open(OUT / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    (OUT / "transcripts").mkdir(exist_ok=True)
    for p in sorted((DATA / "transcripts").glob("*.vtt")):
        (OUT / "transcripts" / (p.stem + ".md")).write_text(f"# Transcript {p.stem}\n\n" + vtt_to_md(p.read_text(encoding="utf-8")), encoding="utf-8")
    return copies, triage

if __name__ == "__main__":
    c, t = write_all()
    gb = sum(x["sizeMB"] for x in c) / 1024
    print(f"route: {len(c)} recordings to copy ({gb:.1f} GB), {len(t)} to triage → out/copy-plan.csv, out/triage.csv")
    print(f"vtt: {len(list((OUT / 'transcripts').glob('*.md')))} transcripts → out/transcripts/")
