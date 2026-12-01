"""Creates the fictional sample data for Day 37 CLERK.

Writes:
  data/routing-rules.csv      document type -> destination library + required columns
  data/intake-documents.json  12 fictional documents dropped into the Intake library,
                              with the metadata an AI extraction step would return (some gaps on purpose)
All companies, people and numbers are fictional (Contoso / Fabrikam style).
"""
import csv, json, pathlib

HERE = pathlib.Path(__file__).resolve().parents[1]
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

RULES = [
    # doc_type, destination_library, required_columns (semicolon separated)
    ("Invoice", "Finance-Invoices", "Vendor;InvoiceNumber;InvoiceDate;Amount;Department"),
    ("Purchase order", "Finance-PurchaseOrders", "Vendor;PONumber;Amount;Department"),
    ("Contract", "Legal-Contracts", "Counterparty;ContractStart;ContractEnd;Owner"),
    ("NDA", "Legal-Contracts", "Counterparty;ContractStart;Owner"),
    ("Policy", "HR-Policies", "PolicyName;EffectiveDate;Owner"),
    ("Timesheet", "HR-Timesheets", "Employee;PeriodEnding;Department"),
]

DOCS = [
    {"file": "INV-77120_Fabrikam.pdf", "excerpt": "Fabrikam Supplies - Invoice INV-77120 - 14 Jan 2027 - Total due USD 4,812.50 - Attn: Facilities",
     "extracted": {"DocType": "Invoice", "Vendor": "Fabrikam Supplies", "InvoiceNumber": "INV-77120", "InvoiceDate": "2027-01-14", "Amount": 4812.50, "Department": "Facilities"}},
    {"file": "scan_0042.pdf", "excerpt": "Northwind Traders invoice 2207 dated 03/02/2027 amount 1,240.00",
     "extracted": {"DocType": "Invoice", "Vendor": "Northwind Traders", "InvoiceNumber": "2207", "InvoiceDate": "2027-02-03", "Amount": 1240.00, "Department": None}},
    {"file": "PO-3381.docx", "excerpt": "Purchase Order PO-3381 to Litware Inc. for 12 laptops, total 14,280.00, requested by IT",
     "extracted": {"DocType": "Purchase order", "Vendor": "Litware Inc.", "PONumber": "PO-3381", "Amount": 14280.00, "Department": "IT"}},
    {"file": "MSA_Adatum_signed.pdf", "excerpt": "Master Services Agreement between Contoso Ltd and Adatum Corporation, effective 1 March 2027, term 24 months",
     "extracted": {"DocType": "Contract", "Counterparty": "Adatum Corporation", "ContractStart": "2027-03-01", "ContractEnd": "2029-02-28", "Owner": None}},
    {"file": "NDA_Tailspin.pdf", "excerpt": "Mutual Non-Disclosure Agreement, Contoso Ltd and Tailspin Toys, dated 20 January 2027, signed for Contoso by Legal",
     "extracted": {"DocType": "NDA", "Counterparty": "Tailspin Toys", "ContractStart": "2027-01-20", "Owner": "Legal team"}},
    {"file": "Remote-work-policy-v3.docx", "excerpt": "Remote Work Policy, version 3, effective 1 April 2027, owner: People & Culture",
     "extracted": {"DocType": "Policy", "PolicyName": "Remote Work Policy", "EffectiveDate": "2027-04-01", "Owner": "People & Culture"}},
    {"file": "timesheet_week6.xlsx", "excerpt": "Timesheet - Employee: Alex Rivera (fictional) - week ending 12 Feb 2027 - Warehouse",
     "extracted": {"DocType": "Timesheet", "Employee": "Alex Rivera", "PeriodEnding": "2027-02-12", "Department": "Warehouse"}},
    {"file": "timesheet_unnamed.xlsx", "excerpt": "Timesheet - week ending 12 Feb 2027 - 38.5 hours",
     "extracted": {"DocType": "Timesheet", "Employee": None, "PeriodEnding": "2027-02-12", "Department": None}},
    {"file": "Fabrikam_credit_note.pdf", "excerpt": "Credit note CN-118 from Fabrikam Supplies against INV-77012",
     "extracted": {"DocType": "Credit note", "Vendor": "Fabrikam Supplies"}},
    {"file": "INV-77120_Fabrikam (1).pdf", "excerpt": "Fabrikam Supplies - Invoice INV-77120 - 14 Jan 2027 - Total due USD 4,812.50 - Attn: Facilities",
     "extracted": {"DocType": "Invoice", "Vendor": "Fabrikam Supplies", "InvoiceNumber": "INV-77120", "InvoiceDate": "2027-01-14", "Amount": 4812.50, "Department": "Facilities"}},
    {"file": "Travel-expenses-policy.pdf", "excerpt": "Travel & Expenses Policy - effective 1 May 2027",
     "extracted": {"DocType": "Policy", "PolicyName": "Travel & Expenses Policy", "EffectiveDate": "2027-05-01", "Owner": None}},
    {"file": "PO-3390.pdf", "excerpt": "PO-3390, Wide World Importers, office chairs x 20, 3,960.00, Facilities",
     "extracted": {"DocType": "Purchase order", "Vendor": "Wide World Importers", "PONumber": "PO-3390", "Amount": 3960.00, "Department": "Facilities"}},
]

with open(DATA / "routing-rules.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["DocType", "DestinationLibrary", "RequiredColumns"])
    w.writerows(RULES)

(DATA / "intake-documents.json").write_text(json.dumps(DOCS, indent=2))
print(f"wrote {len(RULES)} rules and {len(DOCS)} documents")
