"""BRIEF – offline stand-in for the commitment-extraction agent.

The real build uses a Copilot Studio prompt tool (prompts/extract-commitments.md) that returns
the same JSON shape as `extract()` below. This script lets you test the *rules around* the AI:
owner mapping, duplicate detection, "no date" flags, and the daily briefing, with fictional data.

    python scripts/brief.py extract                 # -> out/commitments.json + out/monday-items.json
    python scripts/brief.py brief --today 2027-02-03  # -> out/daily-briefing.md
"""
import argparse, csv, datetime as dt, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
DATE = re.compile(r"\bby (\d{4}-\d{2}-\d{2})\b")
DEPT_WORDS = {"finance": "Finance", "legal": "Legal", "operations": "Operations", "people": "People",
              "communications": "Communications", "technology": "Technology"}
STOP = set("the a an and or for to of by will i we our as it this that with on in be is are".split())
DUP_THRESHOLD = 0.6


def load():
    people = list(csv.DictReader(open(DATA / "people.csv", encoding="utf-8")))
    emails = json.load(open(DATA / "emails.json", encoding="utf-8"))
    existing = list(csv.DictReader(open(DATA / "commitments_existing.csv", encoding="utf-8")))
    transcripts = {p.stem: p.read_text(encoding="utf-8") for p in sorted((DATA / "transcripts").glob("*.vtt"))}
    return people, emails, existing, transcripts


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def person_by(people, **kw):
    k, v = next(iter(kw.items()))
    return next((p for p in people if p[k].lower() == v.lower()), None)


def owner_for(sentence, speaker, people):
    """Speaker owns 'I will'; 'Legal will …' goes to that department's head."""
    first = sentence.split()[0].lower().strip(",:")
    if first in DEPT_WORDS:
        return next((p for p in people if p["department"] == DEPT_WORDS[first]), speaker)
    return speaker


def classify(sentence):
    s = sentence.lower()
    if s.startswith("decision:"):
        return "decision"
    if re.search(r"\b(should probably|at some point|maybe)\b", s):
        return None                     # an idea, not a commitment
    if re.search(r"\b(i|we|\w+) will\b", s) and not s.endswith("?"):
        return "commitment"
    return None


def clean(sentence, kind="commitment"):
    s = re.sub(r"^(decision|action for me|reminder for myself and the office|noted|following up on [^:]+):\s*", "", sentence, flags=re.I)
    s = re.sub(r"^dear [^,]+,\s*", "", s, flags=re.I)
    s = re.sub(r"^(as agreed|understood|on hiring),?\s*", "", s, flags=re.I)
    if kind == "commitment":
        s = re.sub(r"^(i|we|\w+) will (also )?", "", s, flags=re.I)   # "I will send …" -> "Send …"
    s = DATE.sub("", s)
    s = re.sub(r",?\s*as i wrote yesterday", "", s, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip(" .,")
    return s[0].upper() + s[1:] if s else s


def items_from(text, speaker, source, people):
    out = []
    for sent in sentences(text):
        kind = classify(sent)
        if not kind:
            continue
        owner = owner_for(sent, speaker, people) if kind == "commitment" else None
        m = DATE.search(sent)
        out.append({"type": kind, "owner_id": owner["person_id"] if owner else None,
                    "owner": owner["name"] if owner else None,
                    "owner_email": owner["email"] if owner else None, "summary": clean(sent, kind),
                    "due": m.group(1) if m else None, "source": source,
                    "needs_date": kind == "commitment" and not m})
    return out


def parse_vtt(text):
    return re.findall(r"<v ([^>]+)>(.+)", text)


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP}


def similar(a, b):
    ta, tb = tokens(a), tokens(b)
    return len(ta & tb) / max(1, len(ta | tb))


def dedupe(items, existing):
    kept, dups = [], []
    pool = [{"owner_id": e["owner_id"], "summary": e["summary"], "id": e["commitment_id"]} for e in existing]
    for it in items:
        if it["type"] != "commitment":
            kept.append(it); continue
        hit = next((p for p in pool if p["owner_id"] == it["owner_id"]
                    and similar(p["summary"], it["summary"]) >= DUP_THRESHOLD), None)
        if hit:
            dups.append({**it, "duplicate_of": hit["id"]}); continue
        it["id"] = f"C-{100 + len(existing) + 1 + len([k for k in kept if k['type'] == 'commitment']):04d}"
        kept.append(it); pool.append({"owner_id": it["owner_id"], "summary": it["summary"], "id": it["id"]})
    return kept, dups


def extract(people, emails, existing, transcripts):
    raw, ignored = [], []
    for e in emails:
        sender = person_by(people, email=e["from"])
        if not sender:
            ignored.append({"source": e["id"], "reason": "sender not in the responsibility map"}); continue
        raw += items_from(e["body"], sender, e["id"], people)
    for name, text in transcripts.items():
        for speaker, line in parse_vtt(text):
            p = person_by(people, name=speaker)
            raw += items_from(line, p, f"meeting:{name}", people)
    kept, dups = dedupe(raw, existing)
    return {"commitments": [i for i in kept if i["type"] == "commitment"],
            "decisions": [i for i in kept if i["type"] == "decision"],
            "duplicates": dups, "ignored": ignored}


def monday_items(result, board_id="1234567890"):
    """Payloads for the custom connector's create_item operation (monday.com GraphQL API)."""
    q = ("mutation ($board: ID!, $name: String!, $cols: JSON!) "
         "{ create_item (board_id: $board, item_name: $name, column_values: $cols) { id } }")
    return [{"query": q, "variables": {"board": board_id, "name": c["summary"][:255],
             "cols": json.dumps({"person_email": c["owner_email"], "date4": {"date": c["due"]} if c["due"] else None,
                                 "text_source": c["source"], "text_brief_id": c["id"]})}}
            for c in result["commitments"]]


def briefing(result, existing, people, today):
    t = dt.date.fromisoformat(today)
    open_items = [{"id": e["commitment_id"], "owner_id": e["owner_id"], "summary": e["summary"], "due": e["due"]}
                  for e in existing if e["status"] == "Open"] + result["commitments"]
    name = {p["person_id"]: p["name"] for p in people}
    def d(x): return dt.date.fromisoformat(x["due"]) if x.get("due") else None
    overdue = [c for c in open_items if d(c) and d(c) < t]
    soon = [c for c in open_items if d(c) and t <= d(c) <= t + dt.timedelta(days=3)]
    nodate = [c for c in open_items if not c.get("due")]
    line = lambda c: f"- **{c['summary']}** · {name.get(c['owner_id'], '?')} · due {c.get('due') or '—'} · `{c['id']}`"
    md = [f"# Daily briefing · {today}", "", "_Generated by BRIEF from the commitments tracker. Fictional data._", ""]
    md += [f"## 🔴 Overdue ({len(overdue)})"] + [line(c) for c in overdue] + [""]
    md += [f"## 🟠 Due in the next 3 days ({len(soon)})"] + [line(c) for c in soon] + [""]
    md += [f"## ⚪ No due date yet ({len(nodate)}) – ask the owner for a date"] + [line(c) for c in nodate] + [""]
    md += [f"## 🧭 Decisions recorded ({len(result['decisions'])})"] + \
          [f"- {x['summary']} · source `{x['source']}`" for x in result["decisions"]] + [""]
    md += [f"## ♻️ Duplicates skipped ({len(result['duplicates'])})"] + \
          [f"- {x['summary']} → same as `{x['duplicate_of']}`" for x in result["duplicates"]] + [""]
    return "\n".join(md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["extract", "brief"])
    ap.add_argument("--today", default="2027-02-03")
    a = ap.parse_args()
    people, emails, existing, transcripts = load()
    result = extract(people, emails, existing, transcripts)
    OUT.mkdir(exist_ok=True)
    if a.cmd == "extract":
        (OUT / "commitments.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        (OUT / "monday-items.json").write_text(json.dumps(monday_items(result), indent=2), encoding="utf-8")
        print(f"{len(result['commitments'])} commitments, {len(result['decisions'])} decisions, "
              f"{len(result['duplicates'])} duplicates, {len(result['ignored'])} ignored -> out/")
    else:
        (OUT / "daily-briefing.md").write_text(briefing(result, existing, people, a.today), encoding="utf-8")
        print("out/daily-briefing.md")


if __name__ == "__main__":
    main()
