"""Fictional data for TRUSS (Northwind Restoration, a made-up specialty contractor).
Systems are generic: CRM, PM (construction project management) and ACCT (online accounting)."""
import csv, json, random, pathlib
random.seed(40)
D = pathlib.Path(__file__).resolve().parents[1] / "data"; D.mkdir(exist_ok=True)

def w(name, rows):
    with open(D / name, "w", newline="") as f:
        c = csv.DictWriter(f, fieldnames=list(rows[0])); c.writeheader(); c.writerows(rows)

portfolios = [("PF-01", "Contoso Living Trust"), ("PF-02", "Fabrikam Senior Homes")]
regions = [("RG-TX", "Texas", "PF-01"), ("RG-FL", "Florida", "PF-01"), ("RG-GA", "Georgia", "PF-02")]
props, units = [], []
for rid, rname, pf in regions:
    for i in range(1, 4):
        pid = f"PR-{rid[-2:]}{i}"; props.append({"property_id": pid, "name": f"{rname} Residence {i}", "region_id": rid, "portfolio_id": pf})
        for u in range(1, 6):
            units.append({"unit_id": f"{pid}-U{u:02d}", "property_id": pid, "label": f"Unit {100*i+u}"})
w("portfolios.csv", [{"portfolio_id": p, "name": n} for p, n in portfolios])
w("regions.csv", [{"region_id": r, "name": n, "portfolio_id": p} for r, n, p in regions])
w("properties.csv", props); w("units.csv", units)

jobs, refs = [], []
types = ["Water mitigation", "Roof replacement", "Unit turn renovation", "Fire restoration", "Emergency board-up"]
for j in range(1, 31):
    p = random.choice(props); jid = f"JOB-26{j:03d}"
    contract = random.choice([18000, 42000, 65000, 120000, 9500])
    jobs.append({"job_id": jid, "name": f"{random.choice(types)} – {p['name']}", "property_id": p["property_id"],
                 "region_id": p["region_id"], "status": random.choice(["Estimating", "Active", "Active", "Closing"]),
                 "contract_value": contract, "cost_to_date": int(contract * random.uniform(0.1, 0.9)),
                 "project_manager": random.choice(["pm.alex", "pm.jordan", "pm.sam"])})
    refs += [{"job_id": jid, "system": "CRM", "external_id": f"DEAL-{7000+j}"},
             {"job_id": jid, "system": "PM", "external_id": f"{880000+j}"}]
    if j % 3: refs.append({"job_id": jid, "system": "ACCT", "external_id": f"CUST:JOB{j:03d}"})
w("jobs.csv", jobs); w("external_refs.csv", refs)

w("portal_contacts.csv", [
    {"contact": "asset.manager@contoso-living.example", "level": "Portfolio", "scope_id": "PF-01"},
    {"contact": "regional.director.tx@contoso-living.example", "level": "Region", "scope_id": "RG-TX"},
    {"contact": "site.manager.fl2@contoso-living.example", "level": "Property", "scope_id": "PR-FL2"},
    {"contact": "tenant.coord@fabrikam-senior.example", "level": "Unit", "scope_id": "PR-GA1-U03"},
])

# Webhook events as a PM system would send them: retries create duplicates, and order is not guaranteed.
ev = []
for k, j in enumerate(jobs[:8]):
    pm = next(r["external_id"] for r in refs if r["job_id"] == j["job_id"] and r["system"] == "PM")
    e = {"event_id": f"evt-{1000+k}", "system": "PM", "resource": "project", "external_id": pm,
         "updated_at": f"2026-11-{10+k:02d}T09:00:00Z", "payload": {"stage": "Active", "cost_to_date": j["cost_to_date"]}}
    ev.append(e)
    if k % 3 == 0: ev.append(dict(e))  # duplicate delivery (retry)
old = dict(ev[1]); old["event_id"] = "evt-0999"; old["updated_at"] = "2026-11-01T09:00:00Z"; old["payload"] = {"stage": "Estimating", "cost_to_date": 0}
ev.append(old)  # late, older event arriving after a newer one
ev.append({"event_id": "evt-2000", "system": "PM", "resource": "project", "external_id": "999999",
           "updated_at": "2026-11-20T09:00:00Z", "payload": {"stage": "Active", "cost_to_date": 100}})  # unknown job
json.dump(ev, open(D / "webhook-events.json", "w"), indent=2)
print(len(jobs), "jobs,", len(refs), "external refs,", len(ev), "events")
