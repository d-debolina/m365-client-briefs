"""Generate fictional sample data for Day 83 PORCH. All people, offices and events are invented."""
import csv, pathlib

D = pathlib.Path(__file__).resolve().parents[1] / "data"
D.mkdir(exist_ok=True)

staff = [
    # id, name, title, team, office, manager_id, email
    ("P01", "Avery Stone", "Managing Director", "Leadership", "North office", "", "avery@fabrikam-props.example"),
    ("P02", "Jordan Reyes", "Head of Property Management", "Property Management", "North office", "P01", "jordan@fabrikam-props.example"),
    ("P03", "Sam Okafor", "Head of Restorations", "Restorations", "River office", "P01", "sam@fabrikam-props.example"),
    ("P04", "Riley Chen", "Operations & HR Manager", "Operations", "North office", "P01", "riley@fabrikam-props.example"),
    ("P05", "Casey Muller", "Property Manager", "Property Management", "North office", "P02", "casey@fabrikam-props.example"),
    ("P06", "Morgan Lee", "Property Manager", "Property Management", "Hill office", "P02", "morgan@fabrikam-props.example"),
    ("P07", "Taylor Brooks", "Leasing Coordinator", "Property Management", "Hill office", "P02", "taylor@fabrikam-props.example"),
    ("P08", "Quinn Patel", "Maintenance Coordinator", "Property Management", "River office", "P02", "quinn@fabrikam-props.example"),
    ("P09", "Drew Novak", "Restoration Project Lead", "Restorations", "River office", "P03", "drew@fabrikam-props.example"),
    ("P10", "Jamie Fox", "Preservation Specialist", "Restorations", "River office", "P03", "jamie@fabrikam-props.example"),
    ("P11", "Alex Kim", "Site Supervisor", "Restorations", "Hill office", "P09", "alex@fabrikam-props.example"),
    ("P12", "Robin Diaz", "Permits & Compliance Officer", "Restorations", "North office", "P03", "robin@fabrikam-props.example"),
    ("P13", "Hayden Ward", "Bookkeeper", "Operations", "North office", "P04", "hayden@fabrikam-props.example"),
    ("P14", "Parker Shaw", "Office Coordinator", "Operations", "North office", "P04", "parker@fabrikam-props.example"),
    ("P15", "Emerson Hale", "Tenant Relations", "Property Management", "North office", "P02", "emerson@fabrikam-props.example"),
    ("P16", "Rowan Bell", "Restoration Carpenter", "Restorations", "River office", "P09", "rowan@fabrikam-props.example"),
    ("P17", "Skyler Ross", "Marketing Assistant", "Operations", "Hill office", "P04", "skyler@fabrikam-props.example"),
]
with open(D / "staff.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Id", "Name", "JobTitle", "Team", "Office", "ManagerId", "Email"]); w.writerows(staff)

# Requests from the Time Off / Remote work list (the private source). Reason stays private.
requests = [
    ("TO-001", "P05", "Time off", "2027-01-11", "2027-01-15", "Approved", "Family holiday"),
    ("TO-002", "P10", "Remote work", "2027-01-12", "2027-01-12", "Approved", "Contractor visit at home"),
    ("TO-003", "P13", "Time off", "2027-01-18", "2027-01-18", "Pending", "Medical appointment"),
    ("TO-004", "P07", "Time off", "2027-01-20", "2027-01-22", "Rejected", "Conference"),
    ("TO-005", "P09", "Remote work", "2027-01-14", "2027-01-15", "Approved", "Writing report"),
]
with open(D / "time-off-requests.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["RequestId", "PersonId", "Type", "Start", "End", "Status", "PrivateReason"]); w.writerows(requests)

events = [
    ("2027-01-18", "2027-01-18", "Paid holiday", "Company holiday", "", "All offices"),
    ("2027-01-13", "2027-01-13", "Public engagement", "City council – historic district hearing", "P03", "City hall"),
    ("2027-01-21", "2027-01-21", "Public engagement", "Court date – lease dispute (tenant name withheld)", "P02", "County court"),
    ("2027-01-26", "2027-01-26", "Company event", "Quarterly all-hands", "P01", "North office + Teams"),
]
with open(D / "company-events.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Start", "End", "Category", "Title", "OwnerId", "Location"]); w.writerows(events)

sops = [
    ("SOP-PM-001", "New tenant move-in", "Property Management", "P02", "2026-11-02", 12),
    ("SOP-PM-002", "Maintenance request triage", "Property Management", "P08", "2026-06-15", 6),
    ("SOP-RS-001", "Historic material assessment", "Restorations", "P10", "2025-12-01", 12),
    ("SOP-RS-002", "Permit application for listed buildings", "Restorations", "P12", "2026-09-20", 12),
    ("SOP-OP-001", "New starter onboarding", "Operations", "P04", "2026-03-10", 12),
    ("SOP-OP-002", "Invoice approval", "Operations", "P13", "2026-05-05", 6),
]
with open(D / "sop-register.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["SopId", "Title", "Area", "OwnerId", "LastReviewed", "ReviewEveryMonths"]); w.writerows(sops)

perms = [
    ("Home, News, Calendar, Directory", "PORCH Visitors (everyone)", "Read"),
    ("Home, News, Calendar, Directory", "PORCH Members (office coordinators)", "Edit"),
    ("SOP library", "Everyone", "Read"),
    ("SOP library", "SOP Editors (SOP owners)", "Edit"),
    ("Shared Documents / Property Management", "Property Management team", "Edit"),
    ("Shared Documents / Restorations", "Restorations team", "Edit"),
    ("Shared Documents / Operations", "Operations team", "Edit"),
    ("HR & Payroll library", "HR & Payroll (Operations manager + MD)", "Edit"),
    ("Time Off requests list", "Everyone", "Add + read own items"),
    ("Time Off requests list", "Managers", "Read all"),
    ("Company Calendar list", "PORCH Members", "Edit"),
]
with open(D / "permissions-matrix.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Area", "Group", "Level"]); w.writerows(perms)
print("data written")
