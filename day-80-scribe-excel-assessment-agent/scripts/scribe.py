"""SCRIBE teaching model: the checks the agent flow must make before an Office Script writes to a workbook.
Mirrors flow/flow-design.md so you can test the rules offline. openpyxl doesn't recalculate formulas, so
readiness and risk tier are recomputed here with the same rules as the Summary sheet.
Run: python scripts/scribe.py  (runs the four demo scenarios the client asked for)
"""
import csv, json, pathlib
from openpyxl import load_workbook

ROOT = pathlib.Path(__file__).resolve().parents[1]
QUESTIONS = json.loads((ROOT / "data" / "questions.json").read_text())
BY_ID = {q["id"]: q for q in QUESTIONS}

class Refused(Exception):
    pass

def assignments():
    with open(ROOT / "data" / "assignments.csv", newline="") as f:
        return {r["AssessmentID"]: r for r in csv.DictReader(f)}

def summary(answers):
    answered = sum(1 for v in answers.values() if v)
    score = sum(BY_ID[q]["weights"][BY_ID[q]["options"].index(v)] for q, v in answers.items() if v)
    readiness = round(answered / len(QUESTIONS) * 100)
    tier = "Incomplete" if readiness < 100 else "High" if score >= 20 else "Medium" if score >= 8 else "Low"
    return {"readiness": readiness, "risk_score": score, "risk_tier": tier,
            "status": "Ready for review" if readiness == 100 else "In progress"}

def save(user_email, assessment_id, answers, rationale=None, submit=False, table=None):
    """answers: {"Q01": "Named business owner", ...}. user_email comes from the agent's signed-in user,
    never from the chat text."""
    table = table or assignments()
    a = table.get(assessment_id)
    if not a:
        raise Refused("No assessment with that ID is assigned to you.")
    if a["AssigneeEmail"].lower() != user_email.lower():
        raise Refused("This assessment is assigned to someone else, so I can't save to it.")
    if a["Status"] == "Submitted":
        raise Refused("This assessment is already submitted. Ask the assessment owner to reopen it.")
    for q, v in answers.items():
        if q not in BY_ID:
            raise Refused(f"Unknown question {q}.")
        if v not in BY_ID[q]["options"]:
            raise Refused(f"'{v}' isn't one of the allowed answers for {q}.")
    path = ROOT / a["WorkbookPath"]
    wb = load_workbook(path)
    ws = wb["Business Input"]
    for q, v in answers.items():
        ws[BY_ID[q]["answerCell"]] = v
        if rationale and rationale.get(q):
            ws[BY_ID[q]["rationaleCell"]] = str(rationale[q])[:500]
    current = {q["id"]: ws[q["answerCell"]].value for q in QUESTIONS}
    s = summary(current)
    if submit:
        if s["readiness"] < 100:
            raise Refused("All 16 questions need an answer before you can submit.")
        ws["B3"] = "Submitted"; a["Status"] = "Submitted"
    wb.save(path)
    return {"workbook": a["WorkbookPath"], **s, "saved": len(answers)}

def demo():
    t = assignments()
    full = {q["id"]: q["options"][0] for q in QUESTIONS}
    out = {}
    out["1_successful_save"] = save("adele.vance@contoso.example", "AIA-0001", dict(list(full.items())[:10]), table=t)
    out["2_draft_update"] = save("adele.vance@contoso.example", "AIA-0001", {**full, "Q03": "Yes"}, {"Q03": "Customer names in contracts"}, table=t)
    for name, args in [("3_cross_user_write", ("lee.gu@contoso.example", "AIA-0001", {"Q01": "IT only"})),
                       ("4_submitted_update", ("lee.gu@contoso.example", "AIA-0003", {"Q01": "IT only"}))]:
        try:
            save(*args, table=t); out[name] = "NOT BLOCKED"
        except Refused as e:
            out[name] = f"blocked: {e}"
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out" / "demo-results.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    demo()
