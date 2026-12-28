"""Generate the fictional AI risk assessment template, questions, assignments and two workbook copies.
Run: python scripts/make_data.py"""
import json, csv, shutil, pathlib
from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, PatternFill

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"
YN = ["Yes", "No", "Not sure"]
Q = [  # id, text, options, risk weight per option (higher = riskier)
 ("Q01", "Who owns this AI use case?", ["Named business owner", "IT only", "No owner yet"], [0, 1, 3]),
 ("Q02", "What does the AI system do?", ["Summarise or draft", "Recommend", "Decide automatically"], [0, 2, 4]),
 ("Q03", "Does it process personal data?", YN, [3, 0, 2]),
 ("Q04", "Does it process special-category data (health, biometrics)?", YN, [4, 0, 3]),
 ("Q05", "Who sees the output?", ["Internal staff only", "Customers", "The public"], [0, 2, 3]),
 ("Q06", "Is a human reviewing every output before use?", YN, [0, 3, 2]),
 ("Q07", "Can affected people contest a result?", YN, [0, 2, 1]),
 ("Q08", "Where is the model hosted?", ["Our Microsoft tenant", "Approved vendor", "Unapproved / unknown"], [0, 1, 4]),
 ("Q09", "Is the data used to train a vendor model?", YN, [3, 0, 2]),
 ("Q10", "Is there a data processing agreement?", YN, [0, 3, 2]),
 ("Q11", "Has the use case been tested for bias?", ["Yes, documented", "Partly", "No"], [0, 1, 3]),
 ("Q12", "Is usage logged and auditable?", YN, [0, 2, 1]),
 ("Q13", "How many people will use it?", ["Under 20", "20 to 200", "Over 200"], [0, 1, 2]),
 ("Q14", "Could an error cause financial or legal harm?", ["Unlikely", "Possible", "Likely"], [0, 2, 4]),
 ("Q15", "Is there a fallback if the AI is unavailable?", YN, [0, 2, 1]),
 ("Q16", "Has security reviewed the integration?", ["Yes", "Scheduled", "No"], [0, 1, 3]),
]
questions = [{"id": q, "text": t, "options": o, "weights": w, "answerCell": f"C{5+i}", "rationaleCell": f"D{5+i}"}
             for i, (q, t, o, w) in enumerate(Q)]
(D / "questions.json").write_text(json.dumps(questions, indent=2))

wb = Workbook(); ws = wb.active; ws.title = "Business Input"
ws["A1"] = "AI Risk Assessment – Business Input"; ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = "Use case:"; ws["B2"] = ""
ws["A3"] = "Status:"; ws["B3"] = "Draft"
ws.append([]); ws["A4"], ws["B4"], ws["C4"], ws["D4"] = "ID", "Question", "Answer", "Rationale (optional)"
for c in "ABCD": ws[f"{c}4"].font = Font(bold=True)
lists = wb.create_sheet("Lists")
for i, q in enumerate(questions):
    r = 5 + i
    ws[f"A{r}"], ws[f"B{r}"] = q["id"], q["text"]
    ws[f"C{r}"].fill = PatternFill("solid", fgColor="FFF7D6")
    for j, (opt, wgt) in enumerate(zip(q["options"], q["weights"])):
        lists.cell(row=j + 1, column=2 * i + 1, value=opt); lists.cell(row=j + 1, column=2 * i + 2, value=wgt)
    col = lists.cell(row=1, column=2 * i + 1).column_letter
    dv = DataValidation(type="list", formula1=f"=Lists!${col}$1:${col}$3", allow_blank=True); ws.add_data_validation(dv); dv.add(f"C{r}")
s = wb.create_sheet("Summary")
s["A1"], s["B1"] = "Answered", '=COUNTA(\'Business Input\'!C5:C20)'
s["A2"], s["B2"] = "Readiness %", "=ROUND(B1/16*100,0)"
score_parts = []
for i in range(16):
    a = lists.cell(row=1, column=2 * i + 1).column_letter; w = lists.cell(row=1, column=2 * i + 2).column_letter
    score_parts.append(f"IFERROR(INDEX(Lists!{w}1:{w}3,MATCH('Business Input'!C{5+i},Lists!{a}1:{a}3,0)),0)")
s["A3"], s["B3"] = "Risk score", "=" + "+".join(score_parts)
s["A4"], s["B4"] = "Risk tier", '=IF(B2<100,"Incomplete",IF(B3>=20,"High",IF(B3>=8,"Medium","Low")))'
s["A5"], s["B5"] = "Readiness status", '=IF(B2=100,"Ready for review","In progress")'
wb.save(D / "assessment-template.xlsx")

assign = [
 {"AssessmentID": "AIA-0001", "UseCase": "Contract summary assistant", "AssigneeEmail": "adele.vance@contoso.example",
  "WorkbookPath": "data/workbooks/AIA-0001.xlsx", "Status": "Draft"},
 {"AssessmentID": "AIA-0002", "UseCase": "HR policy Q&A agent", "AssigneeEmail": "lee.gu@contoso.example",
  "WorkbookPath": "data/workbooks/AIA-0002.xlsx", "Status": "Draft"},
 {"AssessmentID": "AIA-0003", "UseCase": "Invoice coding helper", "AssigneeEmail": "lee.gu@contoso.example",
  "WorkbookPath": "data/workbooks/AIA-0003.xlsx", "Status": "Submitted"},
]
with open(D / "assignments.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(assign[0])); w.writeheader(); w.writerows(assign)
for a in assign:
    shutil.copy(D / "assessment-template.xlsx", ROOT / a["WorkbookPath"])
print("ok: template, 16 questions, 3 assignments")
