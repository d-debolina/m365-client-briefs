"""Generate the fictional WRENCH sample data (sites, assets, QR labels, requests, budgets, rules).

Run: python scripts/make_data.py
All names are invented (Contoso / Fabrikam style). Nothing here comes from a real organisation.
"""
import csv, json, random, pathlib, datetime as dt

random.seed(87)
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

SITES = [
    ("S01", "Contoso Head Office", "North"),
    ("S02", "Contoso Riverside Depot", "North"),
    ("S03", "Fabrikam Learning Centre", "South"),
    ("S04", "Fabrikam Harbour Warehouse", "South"),
    ("S05", "Northwind Community Clinic", "East"),
    ("S06", "Northwind Hill Office", "East"),
]

CATEGORIES = [
    # code, name, group, default SLA hours, keywords used by the offline baseline classifier
    ("ELE", "Electrical", "Reactive", 24, "light lights socket power breaker tripped fuse switch wiring flicker"),
    ("PLB", "Plumbing", "Reactive", 24, "leak leaking tap toilet drain blocked pipe water flooding sink"),
    ("HVA", "HVAC", "Reactive", 48, "air conditioning ac aircon heating cold hot thermostat ventilation fan"),
    ("SEC", "Security & access", "Reactive", 8, "door lock card reader alarm cctv gate key access"),
    ("CLN", "Cleaning & waste", "Reactive", 72, "clean cleaning bin waste spill rubbish smell pest"),
    ("BLD", "Building fabric", "Reactive", 120, "roof ceiling tile wall paint crack window floor carpet"),
    ("SAF", "Health & safety", "Urgent", 4, "fire extinguisher smoke exposed sparks injury trip hazard gas"),
    ("PPM", "Preventive maintenance", "Planned", 336, "service inspection quarterly annual check planned"),
    ("CAP", "Capital project", "Project", 720, "replace replacement upgrade new install refurbish project"),
]

ASSET_TYPES = [
    ("Air handling unit", "HVA", 18000), ("Split AC unit", "HVA", 2400), ("Boiler", "HVA", 9500),
    ("Distribution board", "ELE", 4200), ("Emergency lighting", "ELE", 900), ("Water heater", "PLB", 1600),
    ("Washroom block", "PLB", 7000), ("Access control door", "SEC", 3100), ("CCTV camera", "SEC", 650),
    ("Fire alarm panel", "SAF", 5200), ("Lift", "BLD", 42000), ("Roof", "BLD", 60000),
]

def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

write("sites.csv", ["site_id", "site_name", "region"], SITES)
write("categories.csv", ["code", "name", "group", "sla_hours", "keywords"], CATEGORIES)

assets, n = [], 0
for sid, sname, _ in SITES:
    for atype, cat, value in random.sample(ASSET_TYPES, 5):
        n += 1
        aid = f"A-{n:04d}"
        installed = dt.date(2010 + random.randint(0, 14), random.randint(1, 12), 1)
        assets.append((aid, sid, atype, cat, f"{atype} {n:02d}", installed.isoformat(), value,
                       random.choice(["Good", "Fair", "Poor"]), f"WRENCH|{sid}|{aid}"))
write("assets.csv", ["asset_id", "site_id", "asset_type", "category", "asset_name", "installed",
                     "replacement_value", "condition", "qr_payload"], assets)
write("qr-labels.csv", ["asset_id", "label_text", "qr_payload"],
      [(a[0], f"{a[4]} · {a[1]} · scan to report a problem", a[8]) for a in assets])

REQUEST_TEXT = [
    ("Lights flickering in the open-plan office", "ELE"), ("Socket in meeting room has no power", "ELE"),
    ("Tap leaking in the ground floor washroom", "PLB"), ("Toilet blocked on level 2", "PLB"),
    ("Air conditioning blowing warm air", "HVA"), ("Heating not working in reception, very cold", "HVA"),
    ("Card reader on the side door not opening", "SEC"), ("Gate stuck open after hours", "SEC"),
    ("Spill in the corridor near the kitchen", "CLN"), ("Bins not emptied and bad smell", "CLN"),
    ("Ceiling tile cracked above desk 14", "BLD"), ("Window will not close in room 3", "BLD"),
    ("Exposed wires and sparks near the printer", "SAF"), ("Fire extinguisher missing from bracket", "SAF"),
    ("Quarterly service due for the boiler", "PPM"), ("Annual inspection of the lift", "PPM"),
    ("Replace the old split AC unit in the server room", "CAP"), ("Upgrade emergency lighting to LED", "CAP"),
]
STATUSES = ["Submitted", "Pending approval", "Approved", "In progress", "On hold", "Completed", "Cancelled"]
base = dt.datetime(2026, 11, 2, 8, 0)
requests = []
for i in range(1, 41):
    text, cat = random.choice(REQUEST_TEXT)
    asset = random.choice([a for a in assets if a[3] == cat] or assets)
    created = base + dt.timedelta(hours=random.randint(0, 24 * 40))
    est = {"CAP": random.choice([4500, 9000, 16000, 38000]), "PPM": random.choice([300, 800, 1500])}.get(
        cat, random.choice([80, 150, 250, 600, 1200, 2600]))
    requests.append((f"REQ-{i:04d}", created.isoformat(timespec="minutes"), asset[1], asset[0], text, cat,
                     random.choice(["mobile-qr", "mobile-qr", "web-form", "email"]), est,
                     random.choice(STATUSES), random.choice(["Tech team A", "Tech team B", "Contractor: Fabrikam Services", ""])))
# Two deliberate near-duplicates of REQ-0005 (same asset, same problem, within 7 days)
first = requests[4]
for k, delta in ((41, 3), (42, 30)):
    t = (dt.datetime.fromisoformat(first[1]) + dt.timedelta(hours=delta)).isoformat(timespec="minutes")
    requests.append((f"REQ-{k:04d}", t, first[2], first[3], first[4].lower() + " again", first[5],
                     "mobile-qr", first[7], "Submitted", ""))
write("requests.csv", ["request_id", "created", "site_id", "asset_id", "description", "true_category",
                       "channel", "estimated_cost", "status", "assigned_to"], requests)

budgets = []
for sid, sname, _ in SITES:
    annual = random.choice([60000, 80000, 120000])
    committed = round(annual * random.uniform(0.35, 0.8))
    spent = round(committed * random.uniform(0.5, 0.95))
    budgets.append((sid, "FY2027", annual, committed, spent))
write("budgets.csv", ["site_id", "fiscal_year", "annual_budget", "committed", "spent"], budgets)

rules = {
    "approval_tiers": [
        {"max_cost": 500, "approver": "Auto-approve (site supervisor informed)"},
        {"max_cost": 5000, "approver": "Facilities manager"},
        {"max_cost": 25000, "approver": "Facilities manager + Finance"},
        {"max_cost": None, "approver": "Capital projects board"},
    ],
    "always_urgent_categories": ["SAF"],
    "duplicate_window_days": 7,
    "duplicate_similarity": 0.5,
    "budget_warning_ratio": 0.6,
}
(DATA / "rules.json").write_text(json.dumps(rules, indent=2))
print(f"{len(SITES)} sites, {len(assets)} assets, {len(requests)} requests written to {DATA}")
