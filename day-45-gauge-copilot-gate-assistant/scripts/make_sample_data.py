"""Create the fictional sample data for Day 45 GAUGE.

Project: "Contoso Field Service Portal" (fictional). Everything here is invented.
Run: python scripts/make_sample_data.py
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

# ---------------------------------------------------------------- playbook
# Each gate has criteria. Each criterion says what evidence counts, from whom, and in which channel.
# "approval" criteria need an explicit approval phrase from a named approver in a written channel.
PLAYBOOK = {
    "project": "Contoso Field Service Portal",
    "approval_phrases": ["i approve", "approved", "sign off", "signed off", "approve this", "formally approve"],
    "not_approval_phrases": ["sounds good", "looks good", "lgtm", "fine by me", "ok with me", "makes sense", "👍"],
    "written_channels": ["email", "approval_record", "signed_file"],
    "gates": [
        {
            "id": "G1", "name": "Plan approved", "order": 1,
            "approvers": ["Megan Bowen (Sponsor)"],
            "criteria": [
                {"id": "G1-C1", "text": "Project plan baselined in the plan workbook", "kind": "file",
                 "evidence": "plan.xlsx has a Baseline date"},
                {"id": "G1-C2", "text": "Sponsor approves the plan in writing", "kind": "approval",
                 "approver": "Megan Bowen"},
            ],
            "plays": [
                {"id": "P-G1-1", "for": "G1-C2", "move": "Send the plan summary with a one-line approval request and a reply-by date."},
            ],
        },
        {
            "id": "G2", "name": "Requirements signed off", "order": 2,
            "approvers": ["Alex Wilber (Business owner)", "Adele Vance (Service lead)"],
            "criteria": [
                {"id": "G2-C1", "text": "Requirements document v1.0 published", "kind": "file",
                 "evidence": "requirements-v1.0.docx exists in the project library"},
                {"id": "G2-C2", "text": "Open questions log has no item marked Blocking", "kind": "file",
                 "evidence": "status file: blocking_questions = 0"},
                {"id": "G2-C3", "text": "Business owner signs off the requirements", "kind": "approval",
                 "approver": "Alex Wilber"},
                {"id": "G2-C4", "text": "Service lead signs off the requirements", "kind": "approval",
                 "approver": "Adele Vance"},
            ],
            "plays": [
                {"id": "P-G2-1", "for": "G2-C2", "move": "Book a 30-minute decision session for each blocking question; record the decision in the log."},
                {"id": "P-G2-2", "for": "G2-C3", "move": "Turn a verbal OK into a written one: reply to the chat with 'Please confirm by email that you sign off v1.0'."},
                {"id": "P-G2-3", "for": "G2-C4", "move": "Send the sign-off request with the 5 changed sections highlighted."},
            ],
        },
        {
            "id": "G3", "name": "Architecture approved", "order": 3,
            "approvers": ["Lee Gu (Enterprise architect)"],
            "criteria": [
                {"id": "G3-C1", "text": "Architecture document reviewed by security", "kind": "file",
                 "evidence": "architecture.docx has a security review comment resolved"},
                {"id": "G3-C2", "text": "Architecture board approves the design", "kind": "approval",
                 "approver": "Lee Gu"},
            ],
            "plays": [
                {"id": "P-G3-1", "for": "G3-C2", "move": "Ask for an agenda slot at the next architecture board, two weeks ahead."},
            ],
        },
    ],
}

# ---------------------------------------------------------------- state + evidence
STATE = {"current_gate": "G2", "last_passed_gate": "G1", "updated": "2027-05-31"}

STATUS = {"blocking_questions": 1, "files": ["plan.xlsx", "requirements-v1.0.docx", "status.xlsx"]}

# Evidence items the assistant might find in mail, chats and files (fictional).
EVIDENCE = [
    {"id": "E1", "date": "2027-05-20", "channel": "email", "from": "Megan Bowen",
     "text": "I approve the baselined plan. Go ahead.", "about": "plan"},
    {"id": "E2", "date": "2027-06-01", "channel": "file", "from": "Project manager",
     "text": "requirements-v1.0.docx published to the project library", "about": "requirements"},
    {"id": "E3", "date": "2027-06-02", "channel": "teams_chat", "from": "Alex Wilber",
     "text": "Sounds good, thanks for pulling the requirements together!", "about": "requirements"},
    {"id": "E4", "date": "2027-06-02", "channel": "meeting_transcript", "from": "Adele Vance",
     "text": "Yes, I'm happy with that, let's sign off later this week.", "about": "requirements"},
    {"id": "E5", "date": "2027-06-03", "channel": "email", "from": "Adele Vance",
     "text": "I formally approve requirements v1.0 for the service team.", "about": "requirements"},
]

def main():
    (DATA / "playbook.json").write_text(json.dumps(PLAYBOOK, indent=2, ensure_ascii=False))
    (DATA / "project_state.json").write_text(json.dumps(STATE, indent=2))
    (DATA / "status.json").write_text(json.dumps(STATUS, indent=2))
    (DATA / "evidence.json").write_text(json.dumps(EVIDENCE, indent=2, ensure_ascii=False))
    print("wrote", ", ".join(p.name for p in sorted(DATA.glob("*.json"))))

if __name__ == "__main__":
    main()
