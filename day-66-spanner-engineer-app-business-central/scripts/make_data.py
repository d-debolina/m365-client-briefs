"""Create the fictional sample data for Day 66 SPANNER (Contoso Lifts, a made-up service company)."""
import csv, json, pathlib
DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
DATA.mkdir(exist_ok=True)

def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

# What Business Central sends (one row per service order line)
write("bc_service_lines.csv", ["company", "order_no", "line_no", "customer", "service_item", "description", "status"], [
    ["CONTOSO", "SO-1001", 10000, "Northwind Offices", "LIFT-01", "Annual service", "Released"],
    ["CONTOSO", "SO-1001", 20000, "Northwind Offices", "LIFT-02", "Annual service", "Released"],
    ["CONTOSO", "SO-1002", 10000, "Fabrikam Mall", "ESC-07", "Replace handrail", "Released"],
    ["CONTOSO", "SO-1003", 10000, "Adventure Works", "LIFT-11", "Door fault", "Released"],
    ["CONTOSO", "SO-1003", 10000, "Adventure Works", "LIFT-11", "Door fault", "Released"],  # webhook delivered twice
    ["CONTOSO", "", 10000, "Tailspin Hotel", "LIFT-20", "No order number", "Released"],      # blank key
])
# What Dataverse already holds
write("dv_service_lines.csv", ["company", "order_no", "line_no", "customer", "service_item", "description", "status"], [
    ["CONTOSO", "SO-1001", 10000, "Northwind Offices", "LIFT-01", "Annual service", "Released"],
    ["CONTOSO", "SO-1002", 10000, "Fabrikam Mall", "ESC-07", "Inspect handrail", "Released"],
])
write("allocations.csv", ["allocation_id", "order_no", "line_no", "engineer", "start", "end", "status"], [
    ["A-01", "SO-1001", 10000, "Alex", "2027-02-01T08:00", "2027-02-01T12:00", "Submitted"],
    ["A-02", "SO-1001", 10000, "Sam", "2027-02-01T08:00", "2027-02-01T12:00", "Submitted"],
    ["A-03", "SO-1001", 20000, "Alex", "2027-02-01T11:00", "2027-02-01T15:00", "Submitted"],   # overlaps A-01
    ["A-04", "SO-1002", 10000, "Priya", "2027-02-02T09:00", "2027-02-02T17:00", "In progress"],
    ["A-05", "SO-1002", 10000, "Sam", "2027-02-02T13:00", "2027-02-02T17:00", "Submitted"],
    ["A-06", "SO-1003", 10000, "Priya", "2027-02-03T09:00", "2027-02-03T11:00", "Submitted"],
])
# Submissions as they arrive after sync. submission_id is made on the phone with GUID().
write("submissions.csv", ["submission_id", "allocation_id", "hours", "item_no", "quantity", "photos", "signature", "received"], [
    ["s-0001", "A-01", 4, "OIL-5L", 2, 3, "yes", "2027-02-01T12:10"],
    ["s-0001", "A-01", 4, "OIL-5L", 2, 3, "yes", "2027-02-01T12:11"],   # the flow ran twice
    ["s-0002", "A-02", 4, "", 0, 0, "yes", "2027-02-01T12:30"],
    ["s-0003", "A-03", 4, "OIL-5L", 1, 2, "yes", "2027-02-01T18:45"],   # worked offline, synced later
    ["s-0004", "A-05", 4, "HANDRAIL-3M", 2, 4, "yes", "2027-02-02T17:20"],
    ["s-0005", "A-06", 2, "DOOR-SENSOR", 1, 2, "no", "2027-02-03T11:15"],  # no signature
    ["s-0006", "A-99", 3, "", 0, 1, "yes", "2027-02-03T12:00"],            # allocation unknown
])
# What was really posted in Business Central (for the reconciliation)
write("bc_posted.csv", ["submission_id", "hours", "item_no", "quantity"], [
    ["s-0001", 4, "OIL-5L", 2],
    ["s-0001", 4, "OIL-5L", 2],      # double posting from before the fix
    ["s-0002", 4, "", 0],
    ["s-0004", 4, "HANDRAIL-3M", 1], # quantity differs
])
env = lambda **k: k
(DATA / "environments.json").write_text(json.dumps({
    "test": {
        "variables": {"spn_BCEnvironment": "Sandbox", "spn_BCCompany": "CONTOSO", "spn_SiteUrl": "https://contoso.example/sites/EngineerTest", "spn_LibraryName": "Job Sheets"},
        "connections": {"Business Central": "svc-engineerapp", "Dataverse": "spn-engineerapp", "SharePoint": "svc-engineerapp"},
        "flows": {"Sync service lines": "On", "Post submission": "On", "File job sheet": "On"}},
    "live": {
        "variables": {"spn_BCEnvironment": "Sandbox", "spn_BCCompany": "CONTOSO", "spn_SiteUrl": "https://contoso.example/sites/EngineerTest"},
        "connections": {"Business Central": "alex.maker", "Dataverse": "spn-engineerapp", "SharePoint": "alex.maker"},
        "flows": {"Sync service lines": "On", "Post submission": "Off", "File job sheet": "On"}},
}, indent=2) + "\n")
print("sample data written to", DATA)
