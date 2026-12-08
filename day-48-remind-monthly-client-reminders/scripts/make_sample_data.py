"""Create the fictional REMIND sample data (Day 48).

Writes data/clients.csv (1,000 clients), data/templates.csv and data/send_log.csv.
Everything is fictional. Emails use the reserved example.com / example.net / example.org domains.
A few rows are deliberately broken so validate_register.py has something to catch.
"""
import csv, pathlib, random

random.seed(48)
HERE = pathlib.Path(__file__).resolve().parents[1]
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

COUNTRIES = {  # country -> (return types, due day)
    "India": (["GST", "TDS"], 20),
    "United Arab Emirates": (["VAT"], 28),
    "United Kingdom": (["VAT", "PAYE"], 7),
    "Singapore": (["GST"], 30),
    "Australia": (["BAS"], 21),
}
PREFIX = ["Contoso", "Fabrikam", "Northwind", "Tailspin", "Adventure", "Litware", "Proseware",
          "Woodgrove", "Alpine", "Lamna", "Margie", "Wingtip", "Trey", "Bellows", "Coho"]
SUFFIX = ["Traders", "Foods", "Logistics", "Textiles", "Studio", "Clinic", "Builders", "Exports",
          "Labs", "Retail", "Motors", "Consulting", "Pharma", "Systems", "Farms"]
DOMAINS = ["example.com", "example.net", "example.org"]


def slug(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())


clients = []
for i in range(1, 1001):
    country = random.choice(list(COUNTRIES))
    rtypes, due = COUNTRIES[country]
    rtype = random.choice(rtypes)
    name = f"{random.choice(PREFIX)} {random.choice(SUFFIX)} {i:04d}"
    dom = f"{slug(name)[:14]}.{random.choice(DOMAINS)}"
    to = f"accounts@{dom}"
    cc = ";".join(f"{p}@{dom}" for p in random.sample(["owner", "finance", "director", "ops"], random.choice([0, 1, 1, 2, 3])))
    clients.append({
        "ClientID": f"CL-{i:04d}", "ClientName": name, "Country": country, "ReturnType": rtype,
        "Frequency": "Quarterly" if rtype == "BAS" else "Monthly", "DueDay": due,
        "ToEmail": to, "CcEmails": cc, "Active": "Yes" if random.random() > 0.04 else "No",
        "Owner": random.choice(["Asha", "Ravi", "Meera", "Karan", "Nisha"]),
    })

# Deliberate problems for the validator
clients[11]["ToEmail"] = "accounts@@broken.example.com"           # invalid To
clients[57]["CcEmails"] = "finance@example.com, owner@example.com"  # comma instead of semicolon
clients[203]["ToEmail"] = ""                                       # missing To
clients[640]["ReturnType"] = "Excise"                               # no template
clients.append(dict(clients[400], ClientID="CL-0401"))              # duplicate ClientID + return type

with open(DATA / "clients.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(clients[0]))
    w.writeheader(); w.writerows(clients)

BODY = ("<p>Dear {{ClientName}} team,</p><p>This is a friendly reminder that your <b>{{ReturnType}}</b> return "
        "for <b>{{Period}}</b> is due on <b>{{DueDate}}</b>.</p><p>Please send us {{Documents}} by {{DocsBy}} "
        "so we can file on time.</p><p>Kind regards,<br/>Client Services</p>"
        "<p style='font-size:11px;color:#666'>Ref: {{RunKey}}</p>")
DOCS = {"GST": "your sales and purchase registers", "TDS": "your payment and deduction details",
        "VAT": "your sales and purchase invoices", "PAYE": "your payroll summary",
        "BAS": "your quarterly sales and expense summary"}
templates = []
for country, (rtypes, _) in COUNTRIES.items():
    for rt in rtypes:
        templates.append({"TemplateKey": f"{country}|{rt}", "Country": country, "ReturnType": rt,
                          "Subject": f"Reminder: {rt} return for {{{{Period}}}} due {{{{DueDate}}}} [{{{{RunKey}}}}]",
                          "BodyHtml": BODY.replace("{{Documents}}", DOCS[rt]), "Active": "Yes"})
templates.append({"TemplateKey": "DEFAULT", "Country": "*", "ReturnType": "*",
                  "Subject": "Reminder: {{ReturnType}} return for {{Period}} [{{RunKey}}]",
                  "BodyHtml": BODY.replace("{{Documents}}", "the documents for this return"), "Active": "No"})
with open(DATA / "templates.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(templates[0]))
    w.writeheader(); w.writerows(templates)

# Send log: the previous run, plus 3 keys for the demo period that were already sent (a re-run must skip them)
log = []
for c in clients[:12]:
    log.append({"RunKey": f"{c['ClientID']}-{c['ReturnType']}-2027-01", "Status": "Sent", "SentAt": "2027-01-01T06:05:00Z", "Attempt": 1})
for c in [c for c in clients[20:] if c["Active"] == "Yes" and c["Frequency"] == "Monthly"][:3]:
    log.append({"RunKey": f"{c['ClientID']}-{c['ReturnType']}-2027-02", "Status": "Sent", "SentAt": "2027-02-01T06:03:00Z", "Attempt": 1})
log.append({"RunKey": f"{clients[30]['ClientID']}-{clients[30]['ReturnType']}-2027-01", "Status": "Bounced", "SentAt": "2027-01-01T06:07:00Z", "Attempt": 1})
with open(DATA / "send_log.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(log[0]))
    w.writeheader(); w.writerows(log)

print(f"clients: {len(clients)} · templates: {len(templates)} · log rows: {len(log)}")
