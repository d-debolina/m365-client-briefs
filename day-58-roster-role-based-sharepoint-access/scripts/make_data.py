"""Generate the fictional Fabrikam Health Services sample data for Day 58 ROSTER.

Everything is invented: people, sites, links and emails use the reserved .example domain.
Run:  python scripts/make_data.py   (rewrites the CSVs in data/)
"""
import csv, pathlib

D = pathlib.Path(__file__).resolve().parents[1] / "data"
DOM = "fabrikam-health.example"


def write(name, header, rows):
    with open(D / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---- staff (HR export) ----
staff = [
    # upn, display name, department, job title, status
    ("avery.lin", "Avery Lin", "Management", "Operations Director", "Active"),
    ("blake.ortiz", "Blake Ortiz", "Intake", "Intake Coordinator", "Active"),
    ("casey.ng", "Casey Ng", "Intake", "Intake Coordinator", "Active"),
    ("dana.reyes", "Dana Reyes", "Intake", "Intake Lead", "Active"),
    ("eli.park", "Eli Park", "Billing", "Billing Specialist", "Active"),
    ("fern.adams", "Fern Adams", "Billing", "Billing Lead", "Active"),
    ("gray.okafor", "Gray Okafor", "Clinical Ops", "Care Coordinator", "Active"),
    ("hana.silva", "Hana Silva", "Clinical Ops", "Clinical Ops Manager", "Active"),
    ("ira.chen", "Ira Chen", "HR", "HR Generalist", "Active"),
    ("jo.malik", "Jo Malik", "IT", "IT Administrator", "Active"),
    ("kai.berg", "Kai Berg", "Clinical Ops", "Care Coordinator", "Leaver"),
    ("lee.santos", "Lee Santos", "Billing", "Billing Specialist", "Leaver"),
]
write("staff.csv", ["upn", "display_name", "department", "job_title", "status"],
      [(f"{u}@{DOM}", n, d, t, s) for u, n, d, t, s in staff])

# ---- role matrix: who gets which group, and what each group gets on which site ----
roles = [
    # role, department, job titles (|-separated, * = any), entra group
    ("All staff", "*", "*", "ROSTER-All-Staff"),
    ("Intake staff", "Intake", "Intake Coordinator|Intake Lead", "ROSTER-Intake-Members"),
    ("Intake lead", "Intake", "Intake Lead", "ROSTER-Intake-Owners"),
    ("Billing staff", "Billing", "Billing Specialist|Billing Lead", "ROSTER-Billing-Members"),
    ("Billing lead", "Billing", "Billing Lead", "ROSTER-Billing-Owners"),
    ("Clinical staff", "Clinical Ops", "Care Coordinator|Clinical Ops Manager", "ROSTER-Clinical-Members"),
    ("Clinical manager", "Clinical Ops", "Clinical Ops Manager", "ROSTER-Clinical-Owners"),
    ("HR staff", "HR", "*", "ROSTER-HR-Members"),
    ("Management", "Management", "*", "ROSTER-Management-Members"),
    ("IT admin", "IT", "IT Administrator", "ROSTER-IT-Admins"),
]
write("role_matrix.csv", ["role", "department", "job_titles", "entra_group"], roles)

# ---- target sites and the access each group gets ----
grants = [
    # site, group, level
    ("Home", "ROSTER-All-Staff", "Read"),
    ("Home", "ROSTER-Management-Members", "Edit"),
    ("Policies", "ROSTER-All-Staff", "Read"),
    ("Policies", "ROSTER-HR-Members", "Edit"),
    ("Intake", "ROSTER-Intake-Members", "Edit"),
    ("Intake", "ROSTER-Intake-Owners", "Full Control"),
    ("Intake", "ROSTER-Billing-Members", "Read"),
    ("Billing", "ROSTER-Billing-Members", "Edit"),
    ("Billing", "ROSTER-Billing-Owners", "Full Control"),
    ("Billing", "ROSTER-Management-Members", "Read"),
    ("ClinicalOps", "ROSTER-Clinical-Members", "Edit"),
    ("ClinicalOps", "ROSTER-Clinical-Owners", "Full Control"),
    ("HR", "ROSTER-HR-Members", "Full Control"),
    ("Management", "ROSTER-Management-Members", "Full Control"),
]
write("target_access.csv", ["site", "entra_group", "level"], grants)

sites = [
    # site, purpose, sensitivity, restricted access control group (blank = none), owner role
    ("Home", "Hub: news, quick links, navigation", "General", "", "Management"),
    ("Policies", "Policies and procedures (read for everyone)", "General", "", "HR staff"),
    ("Intake", "Referrals, intake trackers", "Confidential - PHI", "ROSTER-Intake-Members", "Intake lead"),
    ("Billing", "Claims, payer correspondence", "Confidential - PHI", "ROSTER-Billing-Members", "Billing lead"),
    ("ClinicalOps", "Care coordination documents", "Highly confidential - PHI", "ROSTER-Clinical-Members", "Clinical manager"),
    ("HR", "Personnel files", "Highly confidential", "ROSTER-HR-Members", "HR staff"),
    ("Management", "Board packs, finance", "Confidential", "ROSTER-Management-Members", "Management"),
]
write("target_sites.csv", ["site", "purpose", "sensitivity", "rac_group", "owner_role"], sites)

# ---- current permissions export (what the audit found) ----
U = lambda u: f"{u}@{DOM}"
cur = [
    # site, path, principal, principal_type, level, granted_via, link_scope
    ("Shared", "/Shared Documents", "Everyone except external users", "EEEU", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/Intake", U("blake.ortiz"), "User", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/Intake", U("casey.ng"), "User", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/Intake/Referrals 2026.xlsx", "link-0001", "Link", "Edit", "SharingLink", "Anyone"),
    ("Shared", "/Shared Documents/Billing", U("eli.park"), "User", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/Billing", U("lee.santos"), "User", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/Billing/Claims Tracker.xlsx", "link-0002", "Link", "Edit", "SharingLink", "Organization"),
    ("Shared", "/Shared Documents/Clinical", U("gray.okafor"), "User", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/Clinical", U("kai.berg"), "User", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/Clinical/Care Plans", "link-0003", "Link", "View", "SharingLink", "Organization"),
    ("Shared", "/Shared Documents/Clinical/Care Plans/Discharge checklist.docx", "partner@contoso-clinic.example", "Guest", "View", "SharingLink", "Specific"),
    ("Shared", "/Shared Documents/HR", U("ira.chen"), "User", "Full Control", "Direct", ""),
    ("Shared", "/Shared Documents/HR", U("avery.lin"), "User", "Edit", "Direct", ""),
    ("Shared", "/Shared Documents/HR/Salaries 2026.xlsx", "link-0004", "Link", "View", "SharingLink", "Organization"),
    ("Operations", "/Lists/Intake Tracker", "Operations Members", "SharePointGroup", "Edit", "Inherited", ""),
    ("Operations", "/Lists/Intake Tracker", U("dana.reyes"), "User", "Full Control", "Direct", ""),
    ("Operations", "/Lists/Billing Follow-ups", U("fern.adams"), "User", "Edit", "Direct", ""),
    ("Operations", "/Lists/Billing Follow-ups", U("lee.santos"), "User", "Edit", "Direct", ""),
    ("Operations", "/Lists/Staff Onboarding", U("ira.chen"), "User", "Edit", "Direct", ""),
    ("Operations", "/", "Operations Members", "SharePointGroup", "Edit", "Direct", ""),
    ("Operations", "/", "Operations Visitors", "SharePointGroup", "Read", "Direct", ""),
    ("Management", "/", U("avery.lin"), "User", "Full Control", "Direct", ""),
    ("Management", "/", U("jo.malik"), "User", "Full Control", "Direct", ""),
    ("Management", "/Board", "link-0005", "Link", "View", "SharingLink", "Anyone"),
]
write("current_permissions.csv",
      ["site", "path", "principal", "principal_type", "level", "granted_via", "link_scope"], cur)

# SharePoint group membership in the current tenant
write("current_sp_groups.csv", ["site", "sp_group", "member"], [
    ("Operations", "Operations Members", U(u)) for u in
    ["blake.ortiz", "casey.ng", "dana.reyes", "eli.park", "fern.adams", "gray.okafor", "kai.berg", "lee.santos", "ira.chen"]
] + [("Operations", "Operations Visitors", U(u)) for u in ["avery.lin", "hana.silva"]])

# ---- trackers / flows that depend on current locations (must not break) ----
write("dependencies.csv", ["item", "type", "current_location", "target_location", "owner", "action"], [
    ("Intake Tracker", "SharePoint list", "Operations/Lists/Intake Tracker", "Intake/Lists/Intake Tracker", "dana.reyes", "Move list with ShareGate or re-create + copy; repoint flow"),
    ("New referral alert", "Power Automate flow", "Operations/Lists/Intake Tracker", "Intake/Lists/Intake Tracker", "dana.reyes", "Update site URL in trigger (environment variable)"),
    ("Billing Follow-ups", "SharePoint list", "Operations/Lists/Billing Follow-ups", "Billing/Lists/Billing Follow-ups", "fern.adams", "Move list; keep item IDs if flows use them"),
    ("Claims Tracker.xlsx", "Excel file", "Shared/Billing", "Billing/Documents", "fern.adams", "Move file; update Power BI dataset source"),
    ("Weekly billing report", "Power BI dataset", "Shared/Billing/Claims Tracker.xlsx", "Billing/Documents/Claims Tracker.xlsx", "fern.adams", "Change data source path; refresh"),
    ("Staff Onboarding", "SharePoint list", "Operations/Lists/Staff Onboarding", "HR/Lists/Staff Onboarding", "ira.chen", "Becomes the joiner/leaver trigger list"),
])

# ---- HR changes to process with the joiner / mover / leaver flow ----
write("hr_changes.csv", ["effective_date", "upn", "display_name", "event", "department", "job_title"], [
    ("2027-02-01", U("mo.davies"), "Mo Davies", "Joiner", "Intake", "Intake Coordinator"),
    ("2027-02-01", U("casey.ng"), "Casey Ng", "Mover", "Billing", "Billing Specialist"),
    ("2027-02-01", U("kai.berg"), "Kai Berg", "Leaver", "Clinical Ops", "Care Coordinator"),
    ("2027-02-01", U("lee.santos"), "Lee Santos", "Leaver", "Billing", "Billing Specialist"),
    ("2027-02-03", U("nia.ross"), "Nia Ross", "Joiner", "Clinical Ops", "Clinical Ops Manager"),
])

if __name__ == "__main__":
    print("data written to", D)
