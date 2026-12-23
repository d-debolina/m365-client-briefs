"""PANEL teaching model: who gets nudged, and what the hiring manager receives.

It mirrors the logic of the three Power Automate flows in flow/flow-design.md, so you can test the rules
before you build them. It is not Power Automate itself.

    python scripts/panel.py nudge --now 2027-03-03T12:00     # who gets a Teams reminder right now
    python scripts/panel.py consolidate                       # one summary per interview that is complete
    python scripts/panel.py all --now 2027-03-03T12:00
"""
import argparse, csv, datetime as dt, pathlib, statistics
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
CRITERIA = ("technical", "communication", "culture_add")
# Hours after the interview ends -> what happens if feedback is still missing.
LADDER = [(24, "reminder 1 (Teams card to interviewer)"),
          (48, "reminder 2 (Teams card to interviewer, hiring manager in copy)"),
          (72, "escalate to HR channel")]


def ts(s):
    return dt.datetime.fromisoformat(s)


def load():
    with open(DATA / "interviews.csv") as f:
        interviews = list(csv.DictReader(f))
    with open(DATA / "feedback-responses.csv") as f:
        feedback = list(csv.DictReader(f))
    return interviews, feedback


def step_due(hours_since_end):
    """Highest ladder step reached, or None if it's too early to nudge."""
    due = None
    for h, label in LADDER:
        if hours_since_end >= h:
            due = label
    return due


def nudges(interviews, feedback, now):
    got = {(r["interview_id"], r["interviewer"]) for r in feedback}
    rows = []
    for i in interviews:
        if (i["interview_id"], i["interviewer"]) in got:
            continue
        hours = (now - ts(i["interview_end_utc"])).total_seconds() / 3600
        step = step_due(hours)
        if step:
            rows.append((i["interview_id"], i["candidate"], i["interviewer"], round(hours), step))
    return rows


def consolidate(interviews, feedback):
    panel = defaultdict(set)
    meta = {}
    for i in interviews:
        panel[i["interview_id"]].add(i["interviewer"])
        meta[i["interview_id"]] = i
    by_int = defaultdict(list)
    for r in feedback:
        by_int[r["interview_id"]].append(r)
    done, waiting = {}, {}
    for iid, members in panel.items():
        got = {r["interviewer"] for r in by_int[iid]}
        if members <= got:
            done[iid] = summarise(meta[iid], by_int[iid])
        else:
            waiting[iid] = sorted(members - got)
    return done, waiting


def summarise(meta, rows):
    avg = {c: round(statistics.mean(int(r[c]) for r in rows), 1) for c in CRITERIA}
    recs = defaultdict(int)
    for r in rows:
        recs[r["recommendation"]] += 1
    spread = {c: max(int(r[c]) for r in rows) - min(int(r[c]) for r in rows) for c in CRITERIA}
    positive = {"Hire", "Strong hire"}
    mixed = any(r["recommendation"] in positive for r in rows) and any(r["recommendation"] == "No hire" for r in rows)
    flags = [f"scores on {c} differ by {s}" for c, s in spread.items() if s >= 2]
    if mixed:
        flags.append("panel split between hire and no hire")
    return {"meta": meta, "avg": avg, "recs": dict(recs), "flags": flags, "rows": rows}


def write_nudges(rows, now):
    OUT.mkdir(exist_ok=True)
    lines = [f"# Reminders due at {now:%Y-%m-%d %H:%M} UTC", "",
             "| Interview | Candidate | Interviewer | Hours since end | Action |", "|---|---|---|---|---|"]
    lines += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows] or []
    if not rows:
        lines.append("| - | - | - | - | nothing due |")
    (OUT / "reminders.md").write_text("\n".join(lines) + "\n")


def write_summaries(done, waiting):
    OUT.mkdir(exist_ok=True)
    for iid, s in done.items():
        m = s["meta"]
        lines = [f"# {m['candidate']} – {m['role']} ({m['stage']})", "",
                 f"For: {m['hiring_manager']} · interview {iid} · {len(s['rows'])} of {len(s['rows'])} interviewers replied", "",
                 "## Scores (1–5, average)"]
        lines += [f"- {c.replace('_', ' ').title()}: {v}" for c, v in s["avg"].items()]
        lines += ["", "## Recommendations"] + [f"- {k}: {v}" for k, v in s["recs"].items()]
        lines += ["", "## Worth a conversation"] + ([f"- {f}" for f in s["flags"]] or ["- Nothing: the panel broadly agrees."])
        lines += ["", "## Notes by interviewer"] + [f"- **{r['interviewer']}** ({r['recommendation']}): {r['notes']}" for r in s["rows"]]
        (OUT / f"summary-{iid}.md").write_text("\n".join(lines) + "\n")
    w = ["# Still waiting for feedback", ""] + [f"- {iid}: {', '.join(p)}" for iid, p in sorted(waiting.items())]
    (OUT / "waiting.md").write_text("\n".join(w) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["nudge", "consolidate", "all"])
    ap.add_argument("--now", default="2027-03-03T12:00")
    a = ap.parse_args()
    interviews, feedback = load()
    now = ts(a.now)
    if a.cmd in ("nudge", "all"):
        rows = nudges(interviews, feedback, now)
        write_nudges(rows, now)
        print(f"{len(rows)} reminders due at {now:%Y-%m-%d %H:%M}")
    if a.cmd in ("consolidate", "all"):
        done, waiting = consolidate(interviews, feedback)
        write_summaries(done, waiting)
        print(f"{len(done)} interviews complete and summarised · {len(waiting)} still waiting")


if __name__ == "__main__":
    main()
