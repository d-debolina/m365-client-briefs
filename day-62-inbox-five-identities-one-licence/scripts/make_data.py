"""Regenerate the fictional Day 62 INBOX sample data (standard library only)."""
import csv, json, pathlib, random

DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
DOMAIN = "contoso-homes.example"
random.seed(62)

MAILBOXES = [
    # address, type, licence, send_as_for, purpose, sign_in_blocked, size_gb
    (f"maya.lee@{DOMAIN}", "UserMailbox", "Exchange Online (Plan 1)", "", "Broker's own mailbox; the only signed-in identity", "no", 3.2),
    (f"listings@{DOMAIN}", "SharedMailbox", "", f"maya.lee@{DOMAIN}", "New listing announcements to opted-in contacts", "yes", 0.4),
    (f"buyers@{DOMAIN}", "SharedMailbox", "", f"maya.lee@{DOMAIN}", "Buyer enquiries and first replies", "yes", 0.6),
    (f"sellers@{DOMAIN}", "SharedMailbox", "", f"maya.lee@{DOMAIN}", "Valuation requests from sellers", "yes", 0.5),
    (f"followup@{DOMAIN}", "SharedMailbox", "", f"maya.lee@{DOMAIN}", "Follow-ups, replies and bounce watch", "yes", 0.2),
]

DNS = [
    # type, host, value, note
    ("MX", "@", f"contoso-homes-example.mail.protection.outlook.com", "priority 0; copy the exact value from the admin centre"),
    ("TXT", "@", "v=spf1 include:spf.protection.outlook.com -all", "one SPF record only"),
    ("CNAME", "autodiscover", "autodiscover.outlook.com", "Outlook set-up"),
    ("CNAME", "selector1._domainkey", "selector1-contoso-homes-example._domainkey.contosohomes.n-v1.dkim.mail.microsoft", "copy from Get-DkimSigningConfig"),
    ("CNAME", "selector2._domainkey", "selector2-contoso-homes-example._domainkey.contosohomes.n-v1.dkim.mail.microsoft", "copy from Get-DkimSigningConfig"),
    ("TXT", "_dmarc", f"v=DMARC1; p=none; pct=100; rua=mailto:dmarc@{DOMAIN}", "start at p=none, move to quarantine, then reject"),
]

FIRST = ["Alex", "Sam", "Jordan", "Priya", "Chen", "Lucia", "Omar", "Ines", "Tomas", "Aiko", "Ravi", "Noor", "Ella", "Mateo", "Zara", "Ben", "Hana", "Leo", "Mira", "Kofi"]
LAST = ["Fabrikam", "Northwind", "Tailspin", "Woodgrove", "Litware", "Adatum", "Proseware", "Wingtip"]
CONSENT = ["express"] * 5 + ["implied-existing-client"] * 3 + ["none"] * 2
SEG = ["buyer", "seller", "listing-alert"]

def main():
    DATA.mkdir(exist_ok=True)
    with open(DATA / "mailboxes.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["address", "type", "licence", "send_as_granted_to", "purpose", "sign_in_blocked", "size_gb"]); w.writerows(MAILBOXES)
    with open(DATA / "dns_records.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["type", "host", "value", "note"]); w.writerows(DNS)
    rows = []
    for i in range(40):
        fn, ln = FIRST[i % len(FIRST)], LAST[i % len(LAST)]
        seg = SEG[i % 3]
        rows.append({"prospect_id": f"P-{i+1:03d}", "name": f"{fn} {ln}",
                     "email": f"{fn.lower()}.{ln.lower()}{i+1}@example.net", "segment": seg,
                     "consent_basis": CONSENT[i % len(CONSENT)],
                     "send_from": {"buyer": "buyers", "seller": "sellers", "listing-alert": "listings"}[seg] + f"@{DOMAIN}"})
    with open(DATA / "prospects.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(DATA / "cadence.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["step", "day_offset", "send_from", "template"])
        w.writerows([(1, 0, "segment mailbox", "first-touch"), (2, 4, f"followup@{DOMAIN}", "follow-up-1"), (3, 11, f"followup@{DOMAIN}", "follow-up-2")])
    inbox = [
        {"id": "m1", "mailbox": f"followup@{DOMAIN}", "from": "postmaster@example.net", "subject": "Undeliverable: A home that fits your search",
         "body": f"Delivery has failed to these recipients: {rows[12]['email']}. Remote server returned 550 5.1.1 user unknown"},
        {"id": "m2", "mailbox": f"buyers@{DOMAIN}", "from": rows[3]["email"], "subject": "RE: A home that fits your search",
         "body": "Yes please, can we view it on the weekend?"},
        {"id": "m3", "mailbox": f"followup@{DOMAIN}", "from": "MAILER-DAEMON@example.org", "subject": "Mail delivery failed: returning message to sender",
         "body": f"This message was created automatically. 552 5.2.2 mailbox full: {rows[7]['email']}"},
        {"id": "m4", "mailbox": f"sellers@{DOMAIN}", "from": rows[8]["email"], "subject": "Out of office",
         "body": "I am away until the 20th. Automatic reply."},
        {"id": "m5", "mailbox": f"followup@{DOMAIN}", "from": "postmaster@example.com", "subject": "Delivery delayed: Your valuation",
         "body": f"Delivery to {rows[9]['email']} is delayed. 451 4.4.7 will retry"},
        {"id": "m6", "mailbox": f"listings@{DOMAIN}", "from": rows[14]["email"], "subject": "Unsubscribe",
         "body": "Please stop sending me listing alerts."},
    ]
    (DATA / "inbox_sample.json").write_text(json.dumps(inbox, indent=2))
    print("data written to", DATA)

if __name__ == "__main__":
    main()
