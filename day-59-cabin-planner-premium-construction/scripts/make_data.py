"""Generate fictional sample data for Day 59 CABIN (two cottage builds for 'Northwind Cottages').

Run: python scripts/make_data.py   (rewrites data/*.csv)
"""
import csv, pathlib

D = pathlib.Path(__file__).resolve().parents[1] / "data"
DOM = "northwind-cottages.example"

# id, phase (summary task), task name, duration (working days), predecessors (finish-to-start), milestone?, assignee role
TEMPLATE = [
    ("T01", "Pre-construction", "Building permit approved", 0, "", "Y", "PM"),
    ("T02", "Pre-construction", "Site survey and layout", 3, "", "", "Surveyor"),
    ("T03", "Pre-construction", "Final drawings signed off", 0, "T02", "Y", "Owner"),
    ("T04", "Site and foundation", "Clearing and excavation", 5, "T01;T02", "", "Excavation crew"),
    ("T05", "Site and foundation", "Footings", 4, "T04", "", "Concrete crew"),
    ("T06", "Site and foundation", "Footing inspection", 1, "T05", "", "Inspector"),
    ("T07", "Site and foundation", "Foundation walls", 6, "T06", "", "Concrete crew"),
    ("T08", "Site and foundation", "Backfill and grading", 2, "T07", "", "Excavation crew"),
    ("T09", "Framing", "Floor framing", 4, "T08", "", "Framing crew"),
    ("T10", "Framing", "Wall framing", 8, "T09", "", "Framing crew"),
    ("T11", "Framing", "Roof truss delivery", 15, "T03", "", "Supplier"),
    ("T12", "Framing", "Roof trusses and sheathing", 5, "T10;T11", "", "Framing crew"),
    ("T13", "Framing", "Roofing", 5, "T12", "", "Roofer"),
    ("T14", "Framing", "Window and door delivery", 30, "T03", "", "Supplier"),
    ("T15", "Framing", "Windows and doors installed", 4, "T13;T14", "", "Framing crew"),
    ("T16", "Rough-ins", "Plumbing rough-in", 5, "T13", "", "Plumber"),
    ("T17", "Rough-ins", "Electrical rough-in", 6, "T13", "", "Electrician"),
    ("T18", "Rough-ins", "Heating and ventilation rough-in", 4, "T13", "", "HVAC"),
    ("T19", "Rough-ins", "Rough-in inspection", 1, "T16;T17;T18", "", "Inspector"),
    ("T20", "Close-in", "Insulation and vapour barrier", 3, "T19;T15", "", "Insulation crew"),
    ("T21", "Close-in", "Drywall", 8, "T20", "", "Drywall crew"),
    ("T22", "Finishes", "Kitchen cabinets installed", 4, "T21", "", "Cabinet maker"),
    ("T23", "Finishes", "Flooring", 5, "T21", "", "Flooring crew"),
    ("T24", "Finishes", "Paint and trim", 6, "T22;T23", "", "Finisher"),
    ("T25", "Finishes", "Final inspection", 1, "T24", "", "Inspector"),
    ("T26", "Finishes", "Handover to owner", 0, "T25", "Y", "PM"),
]

PROJECTS = {
    # project, start date, per-project duration tweaks
    "Lakeview": ("2027-04-05", {}),
    "Pinecrest": ("2027-05-03", {"T07": 7, "T10": 9, "T14": 25, "T22": 5}),
}

with open(D / "projects.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["project", "start", "plan_owner", "team"])
    for p, (start, _) in PROJECTS.items():
        w.writerow([p, start, f"sam.rivera@{DOM}", f"CABIN – {p}"])

with open(D / "tasks.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["project", "id", "phase", "task", "duration_days", "predecessors", "milestone", "assignee_role"])
    for p, (_, tweak) in PROJECTS.items():
        for t in TEMPLATE:
            row = list(t)
            row[3] = tweak.get(t[0], t[3])
            w.writerow([p] + row)

with open(D / "calendar.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date", "reason"])
    for d in ["2027-05-31", "2027-07-05", "2027-08-02", "2027-08-03", "2027-08-04", "2027-08-05", "2027-08-06", "2027-09-06"]:
        w.writerow([d, "Site closed (company calendar)"])

with open(D / "delays.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["project", "id", "extra_days", "reason", "logged_by"])
    w.writerow(["Lakeview", "T06", 4, "Inspector rescheduled the footing inspection", "PM"])
    w.writerow(["Lakeview", "T14", 8, "Window supplier pushed delivery", "PM"])
    w.writerow(["Pinecrest", "T04", 3, "Rock found during excavation", "Site lead"])

with open(D / "decisions.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "project", "decision", "owner", "needed_by", "blocks_task", "status"])
    w.writerows([
        ("D01", "Lakeview", "Kitchen cabinet finish and hardware", "Owner (Lakeview)", "2027-06-18", "T22", "Open"),
        ("D02", "Lakeview", "Exterior paint colour", "Owner (Lakeview)", "2027-07-09", "T24", "Open"),
        ("D03", "Pinecrest", "Window grille pattern", "Owner (Pinecrest)", "2027-05-10", "T14", "Decided"),
        ("D04", "Pinecrest", "Flooring material for main floor", "Owner (Pinecrest)", "2027-07-02", "T23", "Open"),
        ("D05", "Lakeview", "Add a second bathroom fan circuit (change order)", "PM", "2027-06-04", "T17", "Open"),
    ])

with open(D / "participants.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "role", "email", "type", "gets"])
    w.writerows([
        ("Sam Rivera", "Project manager (maintains both schedules)", f"sam.rivera@{DOM}", "Internal", "Teams + Planner"),
        ("Alex Moreau", "Site lead", f"alex.moreau@{DOM}", "Internal", "Teams + Planner"),
        ("Jordan Blake", "Office and purchasing", f"jordan.blake@{DOM}", "Internal", "Teams"),
        ("Lakeview owner", "Owner", "lakeview.owner@gmail.example", "External", "Weekly email + decision reminders"),
        ("Pinecrest owner", "Owner", "pinecrest.owner@gmail.example", "External", "Weekly email + decision reminders"),
        ("Roofer", "Trade", "roofing@trade-one.example", "External", "Task reminders by email"),
        ("Electrician", "Trade", "office@spark-electric.example", "External", "Task reminders by email"),
        ("Plumber", "Trade", "jobs@flow-plumbing.example", "External", "Task reminders by email"),
        ("Architect", "Designer", "studio@pine-architects.example", "External", "Weekly email + shared drawings folder"),
    ])

with open(D / "progress.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["project", "id", "percent_complete", "as_of"])
    prog = {
        "Lakeview": {**{f"T{i:02d}": 100 for i in range(1, 13)}, "T14": 100,
                     "T13": 70, "T15": 20, "T16": 30, "T17": 30, "T18": 40},
        "Pinecrest": {**{f"T{i:02d}": 100 for i in range(1, 9)}, "T11": 100, "T09": 75},
    }
    for proj, tasks in prog.items():
        for t, pct in tasks.items():
            w.writerow([proj, t, pct, "2027-06-14"])

print("data written to", D)
