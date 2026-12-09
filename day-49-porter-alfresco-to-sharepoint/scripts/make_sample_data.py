"""Create the fictional Alfresco inventory and mapping files for Day 49 PORTER.

Everything is invented: sites, people (Contoso-style names), groups and documents.
The inventory has the same columns a read-only crawl of the Alfresco REST API v1 / CMIS 1.1
would give you, plus a few deliberate problems for the assessment step.
"""
import csv, pathlib, random

random.seed(49)
ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

SITES = {
    "finance": ("ctso:financeDoc", ["Invoices", "Budgets", "Audit"]),
    "hr": ("ctso:hrDoc", ["Policies", "Contracts", "Training"]),
    "projects": ("ctso:projectDoc", ["Alpha", "Bravo", "Charlie", "Delta"]),
    "quality": ("ctso:qualityDoc", ["SOPs", "Forms", "Deviations"]),
}
PEOPLE = ["avery.fabrikam", "blake.contoso", "casey.northwind", "devon.tailspin", "emery.litware", "frankie.adatum"]
LEFT = ["gale.retired"]  # a leaver: no Entra account any more
EXT = [".docx", ".pdf", ".xlsx", ".pptx", ".msg"]

rows, nid = [], 1000
for site, (ctype, folders) in SITES.items():
    for folder in folders:
        for i in range(1, 91 if site != "projects" else 61):
            nid += 1
            ext = random.choice(EXT)
            name = f"{folder}-{i:03d}{ext}"
            path = f"/Sites/{site}/documentLibrary/{folder}/{name}"
            aspects = ["cm:versionable", "cm:titled"]
            props = {"cm:title": f"{folder} document {i}"}
            if site == "finance":
                aspects.append("ctso:costCentre"); props["ctso:costCentre"] = random.choice(["CC-100", "CC-200", "CC-300"])
            if site == "quality":
                aspects.append("ctso:reviewable"); props["ctso:reviewDate"] = f"2027-0{random.randint(1,9)}-15"
            if site == "hr":
                props["ctso:confidentiality"] = random.choice(["Internal", "Confidential"])
            rows.append({
                "node_id": f"wks-{nid}", "site": site, "path": path, "name": name,
                "node_type": ctype, "aspects": "|".join(aspects),
                "properties": ";".join(f"{k}={v}" for k, v in props.items()),
                "size_bytes": random.randint(20_000, 8_000_000),
                "versions": random.choice([1, 1, 2, 3, 5, 8]),
                "created_by": random.choice(PEOPLE), "modified_by": random.choice(PEOPLE),
                "modified": f"2026-{random.randint(1,11):02d}-{random.randint(1,28):02d}",
                "inherits": "true", "acl": "",
            })

# Deliberate problems for the assessment step
def bad(i, **kw):
    rows[i].update(kw)
bad(5, name='Q3 "final" forecast?.xlsx', path='/Sites/finance/documentLibrary/Budgets/Q3 "final" forecast?.xlsx')
long_folder = "/".join(["Archive of signed supplier agreements and amendments"] * 7)
bad(40, path=f"/Sites/finance/documentLibrary/Audit/{long_folder}/Audit-040.pdf")
bad(120, size_bytes=275 * 1024**3, name="Audit-video-2019.mp4", path="/Sites/finance/documentLibrary/Audit/Audit-video-2019.mp4")
bad(300, versions=740)          # more major versions than the 500 default
bad(301, versions=620)
for i in range(400, 430):       # broken inheritance with a named user ACE (HR contracts)
    bad(i, inherits="false", acl="GROUP_site_hr_SiteManager:Coordinator;" + random.choice(PEOPLE) + ":Consumer")
bad(431, inherits="false", acl="GROUP_site_hr_SiteManager:Coordinator;gale.retired:Collaborator")
bad(500, created_by="gale.retired", modified_by="gale.retired")
bad(700, name="~$lock-file.docx", path="/Sites/projects/documentLibrary/Alpha/~$lock-file.docx")
bad(705, properties="cm:title=Bravo plan;ctso:projectCode=")  # missing required property
bad(810, name="Deviation 12 .pdf", path="/Sites/quality/documentLibrary/Deviations/Deviation 12 .pdf")

with open(DATA / "alfresco_inventory.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

content_map = [
    # alfresco_type_or_aspect, alfresco_property, sp_content_type, sp_column, sp_type, required
    ("ctso:financeDoc", "", "Finance Document", "", "", ""),
    ("ctso:hrDoc", "", "HR Document", "", "", ""),
    ("ctso:projectDoc", "", "Project Document", "", "", ""),
    ("ctso:qualityDoc", "", "Quality Document", "", "", ""),
    ("cm:titled", "cm:title", "*", "Title", "Text", "no"),
    ("ctso:costCentre", "ctso:costCentre", "Finance Document", "CostCentre", "Managed metadata (Cost centres)", "yes"),
    ("ctso:reviewable", "ctso:reviewDate", "Quality Document", "ReviewDate", "Date", "yes"),
    ("ctso:hrDoc", "ctso:confidentiality", "HR Document", "Confidentiality", "Choice (Internal, Confidential)", "yes"),
    ("ctso:projectDoc", "ctso:projectCode", "Project Document", "ProjectCode", "Choice (ALPHA, BRAVO, CHARLIE, DELTA)", "yes"),
    ("cm:versionable", "", "*", "(version history)", "Library versioning", ""),
]
with open(DATA / "content_model_map.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["alfresco_type_or_aspect", "alfresco_property", "sp_content_type", "sp_column", "sp_type", "required"])
    w.writerows(content_map)

auth_map = [
    ("GROUP_site_finance_SiteManager", "Finance Owners", "Full Control"),
    ("GROUP_site_finance_SiteCollaborator", "Finance Members", "Edit"),
    ("GROUP_site_finance_SiteConsumer", "Finance Visitors", "Read"),
    ("GROUP_site_hr_SiteManager", "HR Owners", "Full Control"),
    ("GROUP_site_hr_SiteCollaborator", "HR Members", "Edit"),
    ("GROUP_site_projects_SiteCollaborator", "Projects Members", "Edit"),
    ("GROUP_site_quality_SiteCollaborator", "Quality Members", "Edit"),
] + [(p, p.split(".")[0] + "@contoso.example", "user") for p in PEOPLE]
with open(DATA / "authority_map.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["alfresco_authority", "sharepoint_principal", "kind"])
    w.writerows(auth_map)

# Simulated target manifest after the first wave (finance) for the validate step:
tgt = []
for r in rows:
    if r["site"] != "finance":
        continue
    v = int(r["versions"])
    tgt.append({"node_id": r["node_id"], "target_url": "/sites/finance/Shared Documents" + r["path"].split("documentLibrary", 1)[1],
                "size_bytes": r["size_bytes"], "versions": v, "content_type": "Finance Document"})
held_back = {"wks-1006", "wks-1041", "wks-1121"}  # BLOCK items PORTER holds back
tgt = [t for t in tgt if t["node_id"] not in held_back | {"wks-1151"}]  # wks-1151: really missing
tgt[10]["size_bytes"] = int(tgt[10]["size_bytes"]) - 512        # one size mismatch
tgt[20]["versions"] = 1                                          # versions lost on one file
with open(ROOT / "out" / "target_manifest_finance.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(tgt[0].keys()))
    w.writeheader(); w.writerows(tgt)
print(f"{len(rows)} inventory rows, {len(tgt)} target rows")
