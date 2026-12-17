"""Regenerate the fictional 'approved build workbook' for Day 60 RIGOR (Contoso Health Research Institute).
Standard library only. Run from the day folder: python scripts/make_data.py"""
import csv, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"
random.seed(60)

def write(name, header, rows):
    with open(D / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

# ---- 1. Lists: one main register + nine supporting registers --------------------------------
LISTS = [
    ("ResearchRegister", "Research Register", "main", "One row per research project"),
    ("Investigators", "Investigators", "supporting", "Principal and co-investigators"),
    ("FundingSources", "Funding Sources", "supporting", "Funders, grants and award numbers"),
    ("EthicsReviews", "Ethics Reviews", "supporting", "Ethics submissions, approvals and expiry dates"),
    ("Partners", "Research Partners", "supporting", "Universities and external partners"),
    ("Milestones", "Milestones", "supporting", "Project milestones with due dates"),
    ("Outputs", "Research Outputs", "supporting", "Papers, reports, datasets, presentations"),
    ("RisksIssues", "Risks and Issues", "supporting", "Project risks and issues"),
    ("DataPlans", "Data Management Plans", "supporting", "Where data lives and who may see it"),
    ("Amendments", "Amendments", "supporting", "Approved changes to scope, dates or budget"),
]
write("lists.csv", ["internal_name", "title", "kind", "purpose"], LISTS)

# ---- 2. Fields ------------------------------------------------------------------------------
main_fields = [
    # (internal, display, type, required, indexed, lookup_target)
    ("RefNo", "Reference number", "Text", "yes", "yes", ""),
    ("Title", "Project title", "Text", "yes", "no", ""),
    ("ShortTitle", "Short title", "Text", "no", "no", ""),
    ("Status", "Status", "Choice", "yes", "yes", ""),
    ("Stage", "Stage", "Choice", "yes", "yes", ""),
    ("Department", "Department", "Choice", "yes", "yes", ""),
    ("Theme", "Research theme", "Choice", "yes", "no", ""),
    ("StudyType", "Study type", "Choice", "yes", "no", ""),
    ("Confidentiality", "Confidentiality", "Choice", "yes", "yes", ""),
    ("PI", "Principal investigator", "Lookup", "yes", "yes", "Investigators"),
    ("CoInvestigators", "Co-investigators", "LookupMulti", "no", "no", "Investigators"),
    ("ResearchOfficer", "Research officer", "User", "yes", "yes", ""),
    ("Funder", "Funder", "Lookup", "no", "no", "FundingSources"),
    ("EthicsRef", "Ethics review", "Lookup", "no", "no", "EthicsReviews"),
    ("LeadPartner", "Lead partner", "Lookup", "no", "no", "Partners"),
    ("DataPlan", "Data management plan", "Lookup", "no", "no", "DataPlans"),
    ("SubmittedOn", "Submitted on", "DateTime", "yes", "yes", ""),
    ("ApprovedOn", "Approved on", "DateTime", "no", "no", ""),
    ("StartDate", "Start date", "DateTime", "no", "yes", ""),
    ("EndDate", "Planned end date", "DateTime", "no", "yes", ""),
    ("ActualEnd", "Actual end date", "DateTime", "no", "no", ""),
    ("EthicsExpiry", "Ethics expiry", "DateTime", "no", "yes", ""),
    ("NextReview", "Next review date", "DateTime", "no", "yes", ""),
    ("BudgetTotal", "Total budget", "Currency", "no", "no", ""),
    ("BudgetSpent", "Budget spent", "Currency", "no", "no", ""),
    ("ParticipantsTarget", "Target participants", "Number", "no", "no", ""),
    ("ParticipantsEnrolled", "Enrolled participants", "Number", "no", "no", ""),
    ("Priority", "Priority", "Choice", "no", "no", ""),
    ("RiskRating", "Overall risk", "Choice", "no", "yes", ""),
    ("Summary", "Lay summary", "Note", "no", "no", ""),
    ("Objectives", "Objectives", "Note", "no", "no", ""),
    ("Methods", "Methods summary", "Note", "no", "no", ""),
    ("Keywords", "Keywords", "Text", "no", "no", ""),
    ("ApprovalOutcome", "Approval outcome", "Choice", "no", "no", ""),
    ("ApprovalComments", "Approval comments", "Note", "no", "no", ""),
    ("ApprovedBy", "Approved by", "User", "no", "no", ""),
    ("LastReminder", "Last reminder sent", "DateTime", "no", "no", ""),
    ("ReminderCount", "Reminder count", "Number", "no", "no", ""),
    ("DocFolderUrl", "Document folder", "URL", "no", "no", ""),
    ("ClosureReason", "Closure reason", "Choice", "no", "no", ""),
    ("ClosureNotes", "Closure notes", "Note", "no", "no", ""),
    ("ArchivedOn", "Archived on", "DateTime", "no", "no", ""),
]
extra = [("PortfolioFlag%02d" % i, "Portfolio tag %d" % i, "Boolean", "no", "no", "") for i in range(1, 11)] + \
        [("Kpi%02d" % i, "Reporting measure %d" % i, "Number", "no", "no", "") for i in range(1, 13)]
main_fields += extra
assert len(main_fields) == 64, len(main_fields)
main_fields += [("Sponsor", "Sponsor", "Text", "no", "no", ""), ("Region", "Region", "Choice", "no", "no", ""),
                ("Population", "Population studied", "Choice", "no", "no", ""), ("Setting", "Setting", "Choice", "no", "no", ""),
                ("Phase", "Phase", "Choice", "no", "no", ""), ("Registered", "Publicly registered", "Boolean", "no", "no", ""),
                ("RegistryId", "Registry ID", "Text", "no", "no", ""), ("OpenAccess", "Open access planned", "Boolean", "no", "no", ""),
                ("PortfolioYear", "Portfolio year", "Number", "no", "yes", ""), ("Notes", "Internal notes", "Note", "no", "no", "")]
assert len(main_fields) == 74

rows = [("ResearchRegister",) + f for f in main_fields]
SUP = {
    "Investigators": [("Title", "Name", "Text", "yes", "yes", ""), ("Person", "Person", "User", "yes", "yes", ""), ("Role", "Role", "Choice", "yes", "no", ""), ("Department", "Department", "Choice", "yes", "yes", "")],
    "FundingSources": [("Title", "Funder", "Text", "yes", "yes", ""), ("AwardNo", "Award number", "Text", "no", "no", ""), ("Amount", "Amount", "Currency", "no", "no", ""), ("Project", "Project", "Lookup", "yes", "yes", "ResearchRegister")],
    "EthicsReviews": [("Title", "Ethics reference", "Text", "yes", "yes", ""), ("Committee", "Committee", "Choice", "yes", "no", ""), ("Decision", "Decision", "Choice", "no", "yes", ""), ("ExpiresOn", "Expires on", "DateTime", "no", "yes", ""), ("Project", "Project", "Lookup", "yes", "yes", "ResearchRegister")],
    "Partners": [("Title", "Partner", "Text", "yes", "yes", ""), ("PartnerType", "Type", "Choice", "no", "no", ""), ("AgreementSigned", "Agreement signed", "Boolean", "no", "no", "")],
    "Milestones": [("Title", "Milestone", "Text", "yes", "no", ""), ("Project", "Project", "Lookup", "yes", "yes", "ResearchRegister"), ("DueDate", "Due date", "DateTime", "yes", "yes", ""), ("Done", "Done", "Boolean", "no", "yes", ""), ("Owner", "Owner", "User", "yes", "yes", "")],
    "Outputs": [("Title", "Output title", "Text", "yes", "no", ""), ("Project", "Project", "Lookup", "yes", "yes", "ResearchRegister"), ("OutputType", "Type", "Choice", "yes", "yes", ""), ("PublishedOn", "Published on", "DateTime", "no", "yes", ""), ("Doi", "DOI or link", "URL", "no", "no", "")],
    "RisksIssues": [("Title", "Risk or issue", "Text", "yes", "no", ""), ("Project", "Project", "Lookup", "yes", "yes", "ResearchRegister"), ("Kind", "Kind", "Choice", "yes", "no", ""), ("Rating", "Rating", "Choice", "yes", "yes", ""), ("Owner", "Owner", "User", "yes", "yes", "")],
    "DataPlans": [("Title", "Plan name", "Text", "yes", "no", ""), ("Project", "Project", "Lookup", "yes", "yes", "ResearchRegister"), ("StorageLocation", "Storage location", "Choice", "yes", "no", ""), ("ContainsPersonalData", "Contains personal data", "Boolean", "yes", "yes", ""), ("RetentionYears", "Retention (years)", "Number", "no", "no", "")],
    "Amendments": [("Title", "Amendment", "Text", "yes", "no", ""), ("Project", "Project", "Lookup", "yes", "yes", "ResearchRegister"), ("AmendmentType", "Type", "Choice", "yes", "no", ""), ("Decision", "Decision", "Choice", "no", "yes", ""), ("DecidedOn", "Decided on", "DateTime", "no", "no", "")],
}
for lst, fs in SUP.items():
    rows += [(lst,) + f for f in fs]
write("fields.csv", ["list", "internal_name", "display_name", "type", "required", "indexed", "lookup_list"], rows)

# ---- 3. Views: 84 in total -----------------------------------------------------------------
views = []
def v(lst, name, fields, filt="", top=30):
    views.append((lst, name, ";".join(fields), filt, top))
base = ["RefNo", "Title", "Status", "Stage", "PI", "ResearchOfficer", "Department"]
for st in ["Draft", "Submitted", "Under review", "Approved", "Active", "On hold", "Closing", "Closed"]:
    v("ResearchRegister", f"Status - {st}", base + ["SubmittedOn"], f"Status={st}")
for dep in ["Cardiology", "Oncology", "Public Health", "Paediatrics", "Mental Health", "Nursing"]:
    v("ResearchRegister", f"Department - {dep}", base + ["StartDate", "EndDate"], f"Department={dep}")
v("ResearchRegister", "My projects (PI)", base, "PI=[Me]")
v("ResearchRegister", "My projects (officer)", base, "ResearchOfficer=[Me]")
v("ResearchRegister", "Ethics expiring 60 days", base + ["EthicsRef", "EthicsExpiry"], "EthicsExpiry<=[Today]+60")
v("ResearchRegister", "Reviews due", base + ["NextReview"], "NextReview<=[Today]+30")
v("ResearchRegister", "High risk", base + ["RiskRating"], "RiskRating=High")
v("ResearchRegister", "Confidential", base + ["Confidentiality"], "Confidentiality=Confidential")
v("ResearchRegister", "Funded", base + ["Funder", "BudgetTotal", "BudgetSpent"], "Funder<>''")
v("ResearchRegister", "By portfolio year", base + ["PortfolioYear"], "PortfolioYear=[Current]")
v("ResearchRegister", "Partnered", base + ["LeadPartner"], "LeadPartner<>''")
v("ResearchRegister", "Ending in 90 days", base + ["EndDate"], "EndDate<=[Today]+90")
v("ResearchRegister", "Awaiting approval", base + ["ApprovalOutcome"], "ApprovalOutcome=Pending")
# the two views the approved spec gets wrong (validator should flag them)
v("ResearchRegister", "Portfolio - everything", base + ["CoInvestigators", "Funder", "EthicsRef", "LeadPartner", "DataPlan", "ApprovedBy", "PI.Department", "Funder.AwardNo", "EthicsRef.ExpiresOn", "Created", "Modified", "Author", "Editor"], "", 100)
v("ResearchRegister", "Search by keyword", base + ["Keywords"], "Keywords contains [Input]")
v("ResearchRegister", "All projects", base, "")
v("ResearchRegister", "Closed this year", base + ["ActualEnd", "ClosureReason"], "Status=Closed;ActualEnd>=[YearStart]")
v("ResearchRegister", "Archived", base + ["ArchivedOn"], "ArchivedOn<>''")
sup_views = {
    "Investigators": [("All", ""), ("By department", ""), ("Principal investigators", "Role=Principal"), ("Co-investigators", "Role=Co-investigator"), ("Active", ""), ("Leadership", "")],
    "FundingSources": [("All", ""), ("By project", ""), ("Large awards", "Amount>=100000"), ("No award number", "AwardNo=''"), ("Recent", ""), ("Finance view", "")],
    "EthicsReviews": [("All", ""), ("Pending", "Decision=Pending"), ("Approved", "Decision=Approved"), ("Expiring 60 days", "ExpiresOn<=[Today]+60"), ("By committee", ""), ("Expired", "ExpiresOn<[Today]")],
    "Partners": [("All", ""), ("Universities", "PartnerType=University"), ("Industry", "PartnerType=Industry"), ("Agreement missing", "AgreementSigned=No"), ("By type", ""), ("Recent", "")],
    "Milestones": [("All", ""), ("Due 30 days", "DueDate<=[Today]+30;Done=No"), ("Overdue", "DueDate<[Today];Done=No"), ("My milestones", "Owner=[Me]"), ("Done", "Done=Yes"), ("By project", "")],
    "Outputs": [("All", ""), ("Papers", "OutputType=Paper"), ("Datasets", "OutputType=Dataset"), ("This year", "PublishedOn>=[YearStart]"), ("By project", ""), ("Missing link", "Doi=''")],
    "RisksIssues": [("All", ""), ("High", "Rating=High"), ("My items", "Owner=[Me]"), ("Risks", "Kind=Risk"), ("Issues", "Kind=Issue"), ("By project", "")],
    "DataPlans": [("All", ""), ("Personal data", "ContainsPersonalData=Yes"), ("By storage", ""), ("By project", ""), ("Retention 10y+", "RetentionYears>=10"), ("Recent", "")],
    "Amendments": [("All", ""), ("Pending", "Decision=Pending"), ("Approved", "Decision=Approved"), ("By type", ""), ("By project", ""), ("This year", "DecidedOn>=[YearStart]")],
}
for lst, vs in sup_views.items():
    flds = [f[0] for f in SUP[lst]]
    for name, filt in vs:
        v(lst, name, flds, filt)
assert len(views) == 84, len(views)
write("views.csv", ["list", "view", "fields", "filter", "row_limit"], views)

# ---- 4. Library folders, numbering, roles, flows --------------------------------------------
write("library_folders.csv", ["folder", "purpose"], [
    ("01 Proposal", "Draft and final proposals"), ("02 Ethics", "Ethics submissions and letters"),
    ("03 Contracts", "Agreements with partners and funders"), ("04 Funding", "Award letters and reports to funders"),
    ("05 Protocols", "Protocols and amendments"), ("06 Data Management", "Data management plans (no raw data)"),
    ("07 Progress Reports", "Interim reports"), ("08 Outputs", "Papers, posters, slides"), ("09 Closure", "Final report and closure checklist")])
write("numbering.csv", ["list", "pattern", "example", "set_by"], [
    ("ResearchRegister", "RES-{YYYY}-{ID:0000}", "RES-2027-0007", "Flow F01 on item created (not a calculated column)"),
    ("EthicsReviews", "ETH-{YYYY}-{ID:000}", "ETH-2027-012", "Flow F01"),
    ("Amendments", "AMD-{ParentRef}-{n:00}", "AMD-RES-2027-0007-02", "Flow F01")])
write("roles.csv", ["role", "sharepoint_group", "entra_group", "register", "supporting", "library", "confidential_items"], [
    ("Research office admin", "RIGOR Owners", "sg-rigor-admins", "Full control", "Full control", "Full control", "Yes"),
    ("Research officer", "RIGOR Officers", "sg-rigor-officers", "Edit", "Edit", "Edit", "Yes"),
    ("Investigator", "RIGOR Investigators", "sg-rigor-investigators", "Contribute (own items via view + flow)", "Contribute", "Contribute", "Own projects only"),
    ("Leadership", "RIGOR Readers", "sg-rigor-leadership", "Read", "Read", "Read", "No"),
    ("Freelance implementer", "RIGOR Build (time-limited)", "sg-rigor-build-temp", "Design (dev site only)", "Design (dev site only)", "None in production", "No")])
write("flows.csv", ["id", "name", "trigger", "connectors", "what_it_does", "error_handling"], [
    ("F01", "Reference numbers", "When an item is created (Register, Ethics, Amendments)", "SharePoint", "Writes RES-/ETH-/AMD- reference from the item ID; creates the project folder set in the library", "Try/Catch scope → Errors list + Teams post"),
    ("F02", "New submission", "When Status changes to Submitted", "SharePoint, Office 365 Outlook, Teams", "Notifies the research office and the PI with a deep link", "Try/Catch"),
    ("F03", "Project approval", "When Status changes to Under review", "Approvals, SharePoint", "Two-stage approval (research office → department lead); writes outcome, approver and comments back", "Try/Catch + 7-day timeout → escalation"),
    ("F04", "Ethics expiry reminders", "Recurrence 07:00 daily", "SharePoint, Office 365 Outlook", "60/30/7-day reminders before EthicsExpiry, max one per stage (LastReminder, ReminderCount)", "Try/Catch"),
    ("F05", "Milestone reminders", "Recurrence 07:15 daily", "SharePoint, Office 365 Outlook", "Due-in-7-days and overdue digests per owner", "Try/Catch"),
    ("F06", "Status history", "When an item is modified", "SharePoint", "Appends status changes to a Status History list (who, when, from, to)", "Try/Catch; trigger condition: Status changed"),
    ("F07", "Closure checklist", "When Status changes to Closing", "SharePoint, Planner", "Creates closure tasks; blocks Closed until 09 Closure has the final report", "Try/Catch"),
    ("F08", "Flow health monitor", "Recurrence hourly", "Power Automate Management, Teams", "Lists failed runs of F01–F07 in the last hour and posts a summary", "Itself alerts the admin mailbox on failure")])

# ---- 5. Synthetic test data (never real patients or staff) -----------------------------------
inv = [("Dr Ada Contoso", "Principal", "Cardiology"), ("Dr Ben Fabrikam", "Principal", "Oncology"), ("Dr Chen Northwind", "Principal", "Public Health"),
       ("Dr Dana Tailspin", "Principal", "Paediatrics"), ("Dr Eli Litware", "Co-investigator", "Mental Health"), ("Fay Adatum RN", "Co-investigator", "Nursing"),
       ("Dr Gus Proseware", "Principal", "Mental Health"), ("Hana Woodgrove RN", "Principal", "Nursing")]
write("investigators.csv", ["name", "role", "department", "email"], [(n, r, d, n.lower().replace("dr ", "").replace(" rn", "").replace(" ", ".") + "@contoso-research.example") for n, r, d in inv])
statuses = ["Draft", "Submitted", "Under review", "Approved", "Active", "Active", "Active", "On hold", "Closing", "Closed"]
themes = ["Prevention", "Diagnostics", "Treatment", "Health services", "Workforce"]
proj = []
for i in range(1, 26):
    pi = random.choice([x for x in inv if x[1] == "Principal"])
    st = random.choice(statuses)
    start = f"2027-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
    proj.append((f"RES-2027-{i:04d}", f"Synthetic study {i:02d} – {random.choice(themes).lower()} in {pi[2].lower()}", st, pi[2], pi[0],
                 random.choice(["Internal", "Internal", "Confidential"]), start, random.choice(["Low", "Medium", "High"]),
                 f"2027-{random.randint(1,12):02d}-{random.randint(1,28):02d}" if st in ("Approved", "Active", "On hold") else ""))
write("research_register_sample.csv", ["RefNo", "Title", "Status", "Department", "PI", "Confidentiality", "StartDate", "RiskRating", "EthicsExpiry"], proj)
print("data written:", ", ".join(sorted(p.name for p in D.glob("*.csv"))))
