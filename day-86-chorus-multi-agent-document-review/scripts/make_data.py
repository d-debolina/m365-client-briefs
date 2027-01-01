"""Generate fictional CHORUS sample data: supplier review packs (quote, purchase order, contract, invoice).

Each case folder mimics a SharePoint document set. Some packs contain deliberate mismatches
(amount, currency, payment terms, supplier name, dates) so the checker has something to find.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"
CASES = D / "cases"

# case_id, supplier name per doc (quote, po, contract, invoice), amounts, currency, terms, start dates
cases = [
    # clean pack
    dict(id="CASE-1001", supplier=["Contoso Facilities Ltd"] * 4, amount=[48000, 48000, 48000, 12000],
         currency=["EUR"] * 4, terms=["Net 30"] * 4, start=["2027-02-01"] * 3 + ["2027-02-01"],
         invoice_period="Q1", owner="Alex Morgan"),
    # PO amount differs from contract
    dict(id="CASE-1002", supplier=["Fabrikam Cleaning Services"] * 4, amount=[21500, 25100, 21500, 5375],
         currency=["EUR"] * 4, terms=["Net 30"] * 4, start=["2027-03-01"] * 4,
         invoice_period="Q1", owner="Sam Patel"),
    # currency and payment terms drift
    dict(id="CASE-1003", supplier=["Northwind Logistics"] * 4, amount=[96000, 96000, 96000, 24000],
         currency=["EUR", "EUR", "USD", "EUR"], terms=["Net 45", "Net 45", "Net 60", "Net 45"],
         start=["2027-01-15"] * 4, invoice_period="Q1", owner="Jamie Chen"),
    # supplier legal name differs on invoice + invoice above quarterly share
    dict(id="CASE-1004", supplier=["Adventure Works Catering", "Adventure Works Catering",
                                   "Adventure Works Catering", "Adventure Works Events GmbH"],
         amount=[36000, 36000, 36000, 11000], currency=["EUR"] * 4, terms=["Net 30"] * 4,
         start=["2027-04-01"] * 4, invoice_period="Q2", owner="Riley Brooks"),
    # contract starts after the invoiced quarter has ended
    dict(id="CASE-1005", supplier=["Tailspin IT Support"] * 4, amount=[60000, 60000, 60000, 15000],
         currency=["EUR"] * 4, terms=["Net 30"] * 4, start=["2027-01-01", "2027-01-01", "2027-04-01", "2027-01-01"],
         invoice_period="Q1", owner="Alex Morgan"),
    # high value: needs second approver by rule, otherwise clean
    dict(id="CASE-1006", supplier=["Wide World Security"] * 4, amount=[180000, 180000, 180000, 45000],
         currency=["EUR"] * 4, terms=["Net 30"] * 4, start=["2027-02-15"] * 4,
         invoice_period="Q1", owner="Sam Patel"),
]

DOCS = ["quote", "purchase-order", "contract", "invoice"]
TITLES = {"quote": "Supplier quote", "purchase-order": "Purchase order", "contract": "Service contract",
          "invoice": "Invoice"}

def doc_text(c, i, kind):
    value_label = "Quarterly amount" if kind == "invoice" else "Total annual value"
    return f"""# {TITLES[kind]} – {c['id']}

> Fictional sample document for the CHORUS demo. Not a real company or contract.

| Field | Value |
|---|---|
| Case | {c['id']} |
| Supplier legal name | {c['supplier'][i]} |
| {value_label} | {c['amount'][i]:,} |
| Currency | {c['currency'][i]} |
| Payment terms | {c['terms'][i]} |
| Service start date | {c['start'][i]} |
{"| Invoice period | " + c['invoice_period'] + " 2027 |" if kind == "invoice" else ""}
| Case owner | {c['owner']} |

Scope: facilities-type services as described in the supplier quote. Standard terms and conditions apply.
"""

CASES.mkdir(parents=True, exist_ok=True)
index = []
for c in cases:
    folder = CASES / c["id"]
    folder.mkdir(exist_ok=True)
    fields = {}
    for i, kind in enumerate(DOCS):
        (folder / f"{kind}.md").write_text(doc_text(c, i, kind))
        fields[kind] = {"supplier": c["supplier"][i], "amount": c["amount"][i], "currency": c["currency"][i],
                        "payment_terms": c["terms"][i], "start_date": c["start"][i]}
        if kind == "invoice":
            fields[kind]["invoice_period"] = c["invoice_period"]
    # What the Reader child agent should return (extracted fields + source file), used by tests
    (folder / "extracted.json").write_text(json.dumps({"case_id": c["id"], "owner": c["owner"],
                                                       "documents": fields}, indent=2))
    index.append({"case_id": c["id"], "supplier": c["supplier"][0], "owner": c["owner"]})

(D / "cases.json").write_text(json.dumps(index, indent=2))
(D / "rules.json").write_text(json.dumps({
    "compare_fields": ["supplier", "currency", "payment_terms", "start_date"],
    "amount_tolerance_percent": 1.0,
    "invoice_share_of_annual": {"Q1": 0.25, "Q2": 0.25, "Q3": 0.25, "Q4": 0.25},
    "second_approver_above": 150000,
    "quarter_end": {"Q1": "2027-03-31", "Q2": "2027-06-30", "Q3": "2027-09-30", "Q4": "2027-12-31"},
    "severity": {"supplier": "high", "currency": "high", "amount": "high", "payment_terms": "medium",
                 "start_date": "medium", "invoice_amount": "high", "service_not_started": "medium"}
}, indent=2))
import csv
audit = [  # one full review of CASE-1002, in the chr_auditevent shape (see docs/audit-log.md)
    ("CASE-1002", "read", "Reader", '{"documents": 4}', "conv-0001", "success", "2027-03-02T09:14:05Z"),
    ("CASE-1002", "check", "Checker", '{"findings": 2, "route": "return-to-owner"}', "conv-0001", "success", "2027-03-02T09:14:09Z"),
    ("CASE-1002", "draft", "Drafter", '{"file": "CASE-1002-review-memo-DRAFT.docx"}', "conv-0001", "success", "2027-03-02T09:14:16Z"),
    ("CASE-1002", "approval-sent", "CHORUS", '{"approver": "sam.patel@contoso.example"}', "conv-0001", "success", "2027-03-02T09:14:18Z"),
    ("CASE-1002", "approval-decided", "sam.patel@contoso.example", '{"comment": "PO corrected, resubmit"}', "conv-0001", "rejected", "2027-03-02T11:02:40Z"),
]
with open(D / "audit-sample.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["chr_caseid", "chr_step", "chr_actor", "chr_detail", "chr_conversationid", "chr_outcome", "createdon"])
    w.writerows(audit)
print("data written:", len(cases), "cases")
