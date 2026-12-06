"""GAUGE reference gate check.

Applies the same evidence rules the Copilot agent is told to follow, but deterministically,
so you can compare the agent's weekly answer against a known-good answer.

Rules
- An `approval` criterion is Met only with an explicit approval phrase, from the named approver,
  in a written channel (email, approval record, signed file).
- A casual phrase ("sounds good", "looks good", 👍) or a verbal yes in a meeting is never approval:
  the criterion becomes "Unable to verify" and the matching play is recommended.
- No evidence at all -> "Not met".
- Every recommendation names a play id from the playbook. No play -> no recommendation.

Run: python scripts/gate_check.py            (writes docs/sample-gate-report.md)
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

MET, NOT_MET, UNVERIFIED = "Met", "Not met", "Unable to verify"


def load():
    j = lambda n: json.loads((DATA / n).read_text(encoding="utf-8"))
    return j("playbook.json"), j("project_state.json"), j("status.json"), j("evidence.json")


def classify_text(text, playbook):
    t = text.lower()
    if any(p in t for p in playbook["not_approval_phrases"]):
        return "casual"
    if any(p in t for p in playbook["approval_phrases"]):
        return "explicit"
    return "none"


def check_approval(crit, evidence, playbook):
    hits = [e for e in evidence if e["from"] == crit["approver"]]
    written = playbook["written_channels"]
    for e in sorted(hits, key=lambda e: e["date"], reverse=True):
        kind = classify_text(e["text"], playbook)
        if kind == "explicit" and e["channel"] in written:
            return MET, e["id"], f'explicit approval by {e["from"]} ({e["channel"]}, {e["date"]})'
    if hits:
        e = sorted(hits, key=lambda e: e["date"], reverse=True)[0]
        return UNVERIFIED, e["id"], f'only an informal or spoken reply from {e["from"]} ({e["channel"]}, {e["date"]})'
    return NOT_MET, None, f'no message from {crit["approver"]} found'


def check_file(crit, status, evidence):
    if crit["id"].endswith("C2") and "blocking_questions" in crit["evidence"]:
        n = status.get("blocking_questions")
        if n is None:
            return UNVERIFIED, None, "status file has no blocking_questions value"
        return (MET, "status", "0 blocking questions") if n == 0 else (NOT_MET, "status", f"{n} blocking question(s) open")
    name = crit["evidence"].split()[0]
    if name in status.get("files", []):
        return MET, "status", f"{name} found"
    return NOT_MET, None, f"{name} not found"


def check_gate(gate_id, playbook, status, evidence):
    gate = next(g for g in playbook["gates"] if g["id"] == gate_id)
    rows = []
    for c in gate["criteria"]:
        if c["kind"] == "approval":
            result, ev, why = check_approval(c, evidence, playbook)
        else:
            result, ev, why = check_file(c, status, evidence)
        play = next((p for p in gate["plays"] if p["for"] == c["id"]), None) if result != MET else None
        rows.append({"criterion": c["id"], "text": c["text"], "result": result,
                     "evidence": ev, "why": why, "play": play["id"] if play else None,
                     "move": play["move"] if play else None})
    return gate, rows


def report(gate, rows):
    lines = [f'# Gate check: {gate["id"]} {gate["name"]}', "",
             "| Criterion | Result | Evidence | Why | Play |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f'| {r["criterion"]} {r["text"]} | {r["result"]} | {r["evidence"] or "-"} | {r["why"]} | {r["play"] or "-"} |')
    open_rows = [r for r in rows if r["result"] != MET]
    lines += ["", f'**{len(rows) - len(open_rows)} of {len(rows)} criteria met.**', "", "## Recommended moves", ""]
    for r in open_rows:
        if r["play"]:
            lines.append(f'- **{r["play"]}** ({r["criterion"]}): {r["move"]}')
        else:
            lines.append(f'- {r["criterion"]}: no play in the playbook. Ask the PM, do not invent one.')
    return "\n".join(lines) + "\n"


def main():
    playbook, state, status, evidence = load()
    gate, rows = check_gate(state["current_gate"], playbook, status, evidence)
    md = report(gate, rows)
    out = ROOT / "docs" / "sample-gate-report.md"
    out.write_text(md, encoding="utf-8")
    print(md)
    return 0 if all(r["result"] == MET for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
