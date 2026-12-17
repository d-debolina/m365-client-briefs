"""Day 60 RIGOR – offline twin of the 'build from the approved workbook' approach.

    python scripts/rigor.py validate   # Milestone 1: find what would break BEFORE building
    python scripts/rigor.py provision  # write out/provision.ps1 (PnP PowerShell sample, untested)
    python scripts/rigor.py uat        # write out/uat-script.csv from flows + roles
    python scripts/rigor.py all
Standard library only. Reads data/*.csv (the fictional approved workbook)."""
import csv, pathlib, re, sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
SYSTEM = {"Created": "DateTime", "Modified": "DateTime", "Author": "User", "Editor": "User", "ID": "Counter"}
JOIN_TYPES = {"Lookup", "LookupMulti", "User", "UserMulti"}
LOOKUP_LIMIT = 12          # SharePoint list view lookup threshold (joins per query)
SPEC_MAIN_FIELDS = 74
PHI_PATTERN = re.compile(r"patient|mrn|nhs|dob|birth|diagnos|ssn|medicalrecord", re.I)

def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def load():
    lists = {r["internal_name"]: r for r in read("lists.csv")}
    fields = defaultdict(dict)
    for r in read("fields.csv"):
        fields[r["list"]][r["internal_name"]] = r
    return lists, fields, read("views.csv")

def joins_in_view(view, fields):
    """Count joins: lookup/person columns, system person columns and projected lookup fields (PI.Department)."""
    n = 0
    for f in view["fields"].split(";"):
        if "." in f:
            n += 1
        elif f in fields:
            n += fields[f]["type"] in JOIN_TYPES
        else:
            n += SYSTEM.get(f) == "User"
    return n

def validate(write=True):
    lists, fields, views = load()
    findings = []
    def add(sev, where, rule, msg):
        findings.append({"severity": sev, "where": where, "rule": rule, "finding": msg})

    main = [l for l, r in lists.items() if r["kind"] == "main"][0]
    if len(fields[main]) != SPEC_MAIN_FIELDS:
        add("High", main, "R1 field count", f"{len(fields[main])} fields, spec says {SPEC_MAIN_FIELDS}")
    if len(lists) != 10:
        add("High", "lists", "R1 list count", f"{len(lists)} lists, spec says 1 main + 9 supporting")
    for lst, fs in fields.items():
        for name, f in fs.items():
            if f["type"].startswith("Lookup") and f["lookup_list"] not in lists:
                add("High", f"{lst}.{name}", "R2 lookup target", f"points to missing list {f['lookup_list']}")
            if len(name) > 32 or " " in name:
                add("Medium", f"{lst}.{name}", "R6 internal name", "internal names must be short, no spaces (they never change later)")
            if PHI_PATTERN.search(name) or PHI_PATTERN.search(f["display_name"]):
                add("High", f"{lst}.{name}", "R7 no patient data", "field name suggests patient-identifiable data – not allowed in Lists")
    lookups_main = [n for n, f in fields[main].items() if f["type"] in JOIN_TYPES]
    if len(lookups_main) > LOOKUP_LIMIT:
        add("Medium", main, "R3 default view", f"{len(lookups_main)} lookup/person columns – keep the DEFAULT view under {LOOKUP_LIMIT} or Power BI / connectors that read the default view fail")
    for v in views:
        lst, fs = v["list"], fields[v["list"]]
        where = f"{lst} › {v['view']}"
        for f in v["fields"].split(";"):
            base = f.split(".")[0]
            if base not in fs and base not in SYSTEM:
                add("High", where, "R9 unknown field", f"view uses {f}, which isn't in the workbook")
        j = joins_in_view(v, fs)
        if j > LOOKUP_LIMIT:
            add("High", where, "R3 lookup threshold", f"{j} lookup/person joins (limit {LOOKUP_LIMIT}) – the view will fail to load")
        if v["filter"]:
            for cond in v["filter"].split(";"):
                col = re.split(r"<=|>=|<>|=|<|>| contains ", cond)[0].strip()
                if col in fs and fs[col]["indexed"] != "yes":
                    sev = "Medium" if lists[lst]["kind"] == "main" else "Low"
                    add(sev, where, "R4 index the filter column", f"filters on {col}, which isn't indexed – fine today, breaks past 5,000 items")
                if " contains " in cond:
                    add("Medium", where, "R4 contains filter", "'contains' can't use an index; use search or a choice/tag column")
    # sample data checks
    for r in read("research_register_sample.csv") + read("investigators.csv"):
        for val in r.values():
            if "@" in val and not val.endswith(".example"):
                add("High", "sample data", "R8 synthetic only", f"real-looking email {val}")
    conf = sum(r["Confidentiality"] == "Confidential" for r in read("research_register_sample.csv"))
    add("Info", main, "R10 confidentiality", f"{conf} of 25 sample projects are Confidential. Item-level permissions work, but each one is a unique "
        "security scope (hard limit 50,000 per list; keep it in the low thousands). Propose a separate restricted library for confidential documents – needs written approval because it changes the approved design.")
    order = {"High": 0, "Medium": 1, "Low": 2, "Info": 3}
    findings.sort(key=lambda x: (order[x["severity"]], x["where"]))
    if write:
        OUT.mkdir(exist_ok=True)
        with open(OUT / "validation-findings.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["severity", "where", "rule", "finding"]); w.writeheader(); w.writerows(findings)
        c = Counter(x["severity"] for x in findings)
        lines = ["# RIGOR · Milestone 1 validation report", "",
                 f"Workbook: {len(lists)} lists, {sum(len(x) for x in fields.values())} fields ({len(fields[main])} in the main register), {len(views)} views.", "",
                 f"Findings: **{c['High']} High**, {c['Medium']} Medium, {c['Low']} Low, {c['Info']} Info.", "",
                 "High = must be agreed with the client before the build. Nothing here redesigns the approved system; each item is a question for written approval.", "",
                 "| Severity | Where | Rule | Finding |", "|---|---|---|---|"]
        lines += [f"| {x['severity']} | {x['where']} | {x['rule']} | {x['finding']} |" for x in findings if x["severity"] in ("High", "Medium", "Info")]
        lines += ["", f"Plus {c['Low']} Low findings (non-indexed filters on small supporting lists) in `validation-findings.csv`."]
        (OUT / "validation-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return findings

PNP_TYPE = {"Text": "Text", "Note": "Note", "Choice": "Choice", "DateTime": "DateTime", "Currency": "Currency",
            "Number": "Number", "Boolean": "Boolean", "User": "User", "URL": "URL"}

def provision():
    lists, fields, views = load()
    L = ["# RIGOR provisioning sample – generated from the approved workbook by rigor.py. UNTESTED: run in a DEV site first.",
         "# Needs PnP.PowerShell and your own Entra app registration (Connect-PnPOnline -ClientId). No secrets in this file.",
         "param([Parameter(Mandatory)][string]$SiteUrl, [Parameter(Mandatory)][string]$ClientId)",
         "Connect-PnPOnline -Url $SiteUrl -ClientId $ClientId -Interactive", ""]
    order = ["ResearchRegister"] + sorted(l for l in lists if l != "ResearchRegister")  # all lists exist before any lookup is added
    for l in order:
        L.append(f"New-PnPList -Title '{lists[l]['title']}' -Url 'Lists/{l}' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue")
    L.append("")
    for l in order:
        for name, f in fields[l].items():
            if name == "Title":
                L.append(f"Set-PnPField -List '{lists[l]['title']}' -Identity Title -Values @{{Title='{f['display_name']}'}}")
                continue
            if f["type"].startswith("Lookup"):
                mult = "TRUE" if f["type"] == "LookupMulti" else "FALSE"
                L.append(f"$lk = (Get-PnPList -Identity 'Lists/{f['lookup_list']}').Id")
                L.append(f"Add-PnPFieldFromXml -List '{lists[l]['title']}' -FieldXml \"<Field Type='{'LookupMulti' if mult=='TRUE' else 'Lookup'}' Mult='{mult}' DisplayName='{f['display_name']}' Name='{name}' StaticName='{name}' List='{{$lk}}' ShowField='Title' Required='{'TRUE' if f['required']=='yes' else 'FALSE'}' />\"")
            else:
                L.append(f"Add-PnPField -List '{lists[l]['title']}' -DisplayName '{f['display_name']}' -InternalName '{name}' -Type {PNP_TYPE[f['type']]}{' -Required' if f['required']=='yes' else ''} -AddToDefaultView:${'true' if name in ('RefNo','Status','PI') else 'false'}")
            if f["indexed"] == "yes":
                L.append(f"Set-PnPField -List '{lists[l]['title']}' -Identity '{name}' -Values @{{Indexed=$true}}")
    L.append("")
    for v in views:
        flds = ",".join(f"'{x}'" for x in v["fields"].split(";") if "." not in x)
        L.append(f"Add-PnPView -List '{lists[v['list']]['title']}' -Title '{v['view']}' -Fields {flds} -RowLimit {v['row_limit']}  # filter: {v['filter'] or 'none'}")
    L.append("")
    for r in read("library_folders.csv"):
        L.append(f"Add-PnPFolder -Name '{r['folder']}' -Folder 'Research Documents' -ErrorAction SilentlyContinue")
    L.append("")
    for r in read("roles.csv"):
        L.append(f"New-PnPGroup -Title '{r['sharepoint_group']}' -ErrorAction SilentlyContinue  # add Entra group {r['entra_group']} as the only member")
    L.append("Write-Host 'Done. Now run rigor.py validate against the live site export and compare.'")
    OUT.mkdir(exist_ok=True)
    (OUT / "provision.ps1").write_text("\n".join(L) + "\n", encoding="utf-8")
    return len(L)

def uat():
    rows = []
    n = 0
    def t(area, step, expect):
        nonlocal n; n += 1
        rows.append({"id": f"UAT-{n:03d}", "area": area, "step": step, "expected": expect, "result": "", "tester": ""})
    for f in read("flows.csv"):
        t(f"{f['id']} {f['name']}", f"Happy path: {f['trigger']}", f["what_it_does"])
        t(f"{f['id']} {f['name']}", "Failure path: remove the flow connection's access to the list, trigger again", "Catch scope logs to Errors list and posts to Teams within 5 minutes")
    for r in read("roles.csv"):
        t(f"Permissions · {r['role']}", "Sign in as a synthetic test user in this role; open the register, a supporting list and the library",
          f"Register: {r['register']} · Supporting: {r['supporting']} · Library: {r['library']} · Confidential items: {r['confidential_items']}")
    for r in read("numbering.csv"):
        t(f"Numbering · {r['list']}", "Create two items quickly one after the other", f"Unique references in pattern {r['pattern']} (e.g. {r['example']}), no gaps from the same ID")
    t("Data rule", "Try to save a field value that looks like a patient identifier", "Validation formula / column rule blocks it; training says no patient data in Lists")
    OUT.mkdir(exist_ok=True)
    with open(OUT / "uat-script.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("validate", "all"):
        fs = validate(); c = Counter(x["severity"] for x in fs)
        print(f"validate: {len(fs)} findings ({c['High']} High, {c['Medium']} Medium, {c['Low']} Low, {c['Info']} Info) → out/validation-report.md")
    if cmd in ("provision", "all"):
        print(f"provision: {provision()} lines → out/provision.ps1")
    if cmd in ("uat", "all"):
        print(f"uat: {len(uat())} test steps → out/uat-script.csv")
