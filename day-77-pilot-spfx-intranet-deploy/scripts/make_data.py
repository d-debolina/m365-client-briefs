"""Regenerate the fictional PILOT sample data (Contoso Property Group). No real people, tenants or IDs."""
import csv, random, pathlib
random.seed(77)
D = pathlib.Path(__file__).resolve().parents[1] / "data"
D.mkdir(exist_ok=True)

def w(name, rows):
    with open(D / name, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)

# Runbook steps as they were actually run (one deliberate mistake: a live run with no -WhatIf before it)
steps = []
order = ["01-Groups", "02-HubSite", "03-EntitySites", "04-Libraries", "05-Columns", "06-Lists",
         "07-Folders", "08-AppCatalog", "09-FunctionApps", "10-SitesSelected", "11-Labels", "12-Migrate"]
for tenant, day in (("test", 4), ("prod", 18)):
    for i, s in enumerate(order):
        date = f"2027-01-{day + i // 4:02d}"
        skip_whatif = tenant == "prod" and s == "07-Folders"
        if not skip_whatif:
            steps.append(dict(tenant=tenant, step=s, mode="WhatIf", date=date, go_ahead="", result="OK"))
        steps.append(dict(tenant=tenant, step=s, mode="Live", date=date,
                          go_ahead="" if tenant == "test" else f"GA-{len(steps):03d}", result="OK"))
w("run-log.csv", steps)

# Sites the record-folder Function may write to (Sites.Selected), plus one that should NOT be there
w("site-grants.csv", [
    dict(app="func-recordfolders", site="/sites/cpg-loans", role="write"),
    dict(app="func-recordfolders", site="/sites/cpg-contracts", role="write"),
    dict(app="func-recordfolders", site="/sites/cpg-hr", role="write"),
    dict(app="func-decisions", site="/sites/cpg-loans", role="read"),
])
w("approved-sites.csv", [dict(app="func-recordfolders", site="/sites/cpg-loans"),
                         dict(app="func-recordfolders", site="/sites/cpg-contracts"),
                         dict(app="func-decisions", site="/sites/cpg-loans")])

# Migration inventory (source) and what landed in SharePoint (target); a few rows broken on purpose
authors = ["avery.lee@contoso.example", "jordan.diaz@contoso.example", "sam.okafor@contoso.example",
           "riley.chen@contoso.example"]
src, tgt = [], []
for i in range(1, 121):
    lib = random.choice(["Loans", "Draws", "Contracts"])
    row = dict(path=f"/{lib}/LN-{1000 + i}/doc-{i:03d}.pdf", versions=random.randint(1, 6),
               author=random.choice(authors), modified=f"2026-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
               label="Executed record" if lib == "Contracts" and i % 3 == 0 else "")
    src.append(row)
    t = dict(row)
    if i == 17: continue                          # missing in target
    if i == 42: t["versions"] = 1                 # version history lost
    if i == 63: t["author"] = "svc-migration@contoso.example"   # author overwritten by the service account
    if i == 90 and row["label"]: t["label"] = ""  # label lost
    tgt.append(t)
w("migration-source.csv", src)
w("migration-target.csv", tgt)

# Agent access: only from an approved, dated clearance that hasn't expired
w("agent-clearances.csv", [
    dict(agent="LoanDeskAgent", site="/sites/cpg-loans", approved_by="cio@contoso.example", approved="2027-01-10", expires="2027-04-10"),
    dict(agent="LoanDeskAgent", site="/sites/cpg-contracts", approved_by="", approved="", expires=""),
    dict(agent="FAQAgent", site="/sites/cpg-intranet", approved_by="comms@contoso.example", approved="2026-10-01", expires="2026-12-31"),
])
print("data written to", D)
