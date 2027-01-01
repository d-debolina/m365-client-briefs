"""Draft a review memo from the Word template (what the Drafter child agent's agent flow does).

In the tenant, the agent flow uses Word Online (Business) → "Populate a Microsoft Word template" with
content controls named like the keys below. Locally we mimic it with python-docx so you can see the output.
Every memo is marked DRAFT until a human approves it.
"""
import datetime, json, pathlib, sys
from docx import Document
from docx.shared import Pt

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import chorus_check as cc

TEMPLATE = ROOT / "data" / "review-memo-template.docx"


def make_template():
    """Create the template with {{placeholders}} (content controls in the real Word template)."""
    d = Document()
    d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(11)
    d.add_heading("Supplier pack review – {{case_id}}", 1)
    d.add_paragraph("Status: {{status}}")
    d.add_paragraph("Supplier: {{supplier}}")
    d.add_paragraph("Case owner: {{owner}}")
    d.add_paragraph("Contract value: {{amount}} {{currency}}")
    d.add_heading("Findings", 2)
    d.add_paragraph("{{findings}}")
    d.add_heading("Recommended next step", 2)
    d.add_paragraph("{{route}}")
    d.add_paragraph("Sources: {{sources}}")
    d.add_paragraph("Drafted by CHORUS on {{date}}. A person must approve this memo before it is sent.")
    TEMPLATE.parent.mkdir(exist_ok=True)
    d.save(TEMPLATE)


NEXT = {"return-to-owner": "Return the pack to the case owner to correct the documents listed above.",
        "two-stage-approval": "Approve in two stages: case owner, then finance lead (value above threshold).",
        "single-approval": "Case owner approves the memo."}


def draft(case_id, date=None):
    ex = cc.load_case(case_id)
    f = cc.check(ex)
    values = {
        "case_id": case_id, "status": "DRAFT – awaiting human approval",
        "supplier": ex["documents"]["contract"]["supplier"], "owner": ex["owner"],
        "amount": f"{ex['documents']['contract']['amount']:,}", "currency": ex["documents"]["contract"]["currency"],
        "findings": "\n".join(f"[{x['severity']}] {x['message']} ({', '.join(x['documents'])})" for x in f)
                    or "No mismatches found across quote, purchase order, contract and invoice.",
        "route": NEXT[cc.route(ex, f)],
        "sources": ", ".join(f"{case_id}/{k}.md" for k in cc.ORDER),
        "date": date or datetime.date.today().isoformat(),
    }
    d = Document(TEMPLATE)
    for p in d.paragraphs:
        for k, v in values.items():
            if "{{" + k + "}}" in p.text:
                p.text = p.text.replace("{{" + k + "}}", v)
    out = ROOT / "out" / f"{case_id}-review-memo-DRAFT.docx"
    out.parent.mkdir(exist_ok=True)
    d.save(out)
    return out, values


if __name__ == "__main__":
    make_template()
    for cid in sys.argv[1:] or ["CASE-1002", "CASE-1006"]:
        path, _ = draft(cid)
        print("wrote", path.relative_to(ROOT))
