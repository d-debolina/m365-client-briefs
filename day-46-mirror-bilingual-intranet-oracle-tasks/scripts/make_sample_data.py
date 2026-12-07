"""Create the fictional sample data for Day 46 MIRROR.

Everything is invented: Fabrikam Holdings, its people, its Oracle usernames and its tasks.
Run from anywhere: python scripts/make_sample_data.py
"""
import csv, json, pathlib, random
from datetime import datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
random.seed(46)

# ---------- Information architecture: 1 home site + 5 department sites ----------
departments = [
    ("hr", "Human Resources", "الموارد البشرية"),
    ("finance", "Finance", "المالية"),
    ("it", "Information Technology", "تقنية المعلومات"),
    ("operations", "Operations", "العمليات"),
    ("comms", "Corporate Communications", "الاتصال المؤسسي"),
]
home_sections = [
    ("hero", "Hero", "News highlights (pinned)", "أبرز الأخبار"),
    ("news", "News", "Organisation news, translated pages", "الأخبار"),
    ("announcements", "News (announcement layout)", "Announcements", "الإعلانات"),
    ("leadership", "Text + Image", "Leadership message", "كلمة القيادة"),
    ("my-oracle-tasks", "MIRROR: My Oracle tasks (SPFx)", "Pending approvals, read-only", "مهامي في أوراكل"),
    ("quick-links", "Quick links", "Top 8 tools", "روابط سريعة"),
    ("media", "Image gallery + Stream video", "Photo and video centre", "مركز الصور والفيديو"),
    ("documents", "Document library", "Policies and forms", "السياسات والنماذج"),
    ("people", "People", "Employee directory and org chart (profile card)", "دليل الموظفين"),
    ("new-joiners", "Highlighted content (Lists)", "New joiners", "المنضمون الجدد"),
    ("celebrations", "Highlighted content (Lists)", "Birthdays and recognition", "أعياد الميلاد والتكريم"),
]
ia = {
    "organisation": "Fabrikam Holdings (fictional)",
    "languages": {"default": "ar-SA (right to left)", "translation": ["en-US"]},
    "homeSite": {
        "url": "/sites/fabrikam-home",
        "type": "Communication site, set as SharePoint home site",
        "sections": [
            {"id": s[0], "webPart": s[1], "purposeEn": s[2], "titleAr": s[3]} for s in home_sections
        ],
    },
    "hub": "Fabrikam Intranet hub (home site is the hub)",
    "departmentSites": [
        {"url": f"/sites/fab-{d[0]}", "titleEn": d[1], "titleAr": d[2],
         "template": "MIRROR Department (site template)", "associatedToHub": True}
        for d in departments
    ],
    "globalNavigation": [
        {"en": "Home", "ar": "الرئيسية"},
        {"en": "Departments", "ar": "الإدارات", "children": [d[1] for d in departments]},
        {"en": "Policies", "ar": "السياسات"},
        {"en": "People", "ar": "الموظفون"},
        {"en": "Help", "ar": "المساعدة"},
    ],
}
(DATA / "intranet_ia.json").write_text(json.dumps(ia, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- People: Entra UPN -> Oracle username map ----------
people = [
    ("mona.haddad", "Mona Haddad", "HR Manager", "MHADDAD"),
    ("omar.saleh", "Omar Saleh", "Finance Manager", "OSALEH"),
    ("lina.nasser", "Lina Nasser", "IT Manager", "LNASSER"),
    ("karim.aziz", "Karim Aziz", "Operations Manager", "KAZIZ"),
    ("sara.khalil", "Sara Khalil", "Comms Lead", ""),          # no Oracle account
    ("yousef.ali", "Yousef Ali", "Analyst", "YALI"),            # Oracle user, no pending tasks
]
with open(DATA / "user_map.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["entra_upn", "display_name", "job_title", "oracle_username"])
    for p in people:
        w.writerow([f"{p[0]}@fabrikam.example", p[1], p[2], p[3]])

# ---------- Mock Oracle Fusion pending approvals (shape loosely follows the BPM task list) ----------
task_types = [
    ("Expense report", "Expense Report EXM{n} for {amt} SAR"),
    ("Purchase requisition", "Requisition REQ{n}: {item}"),
    ("Absence request", "Annual leave request {days} days"),
    ("Invoice approval", "Supplier invoice INV{n} for {amt} SAR"),
    ("Journal approval", "Journal batch JB{n}"),
]
items = ["Laptops (6)", "Office chairs (12)", "Network switch", "Training course", "Printer toner"]
base = datetime(2027, 1, 4, 8, 0)
tasks, n = [], 1000
assignees = {"MHADDAD": 4, "OSALEH": 7, "LNASSER": 3, "KAZIZ": 5}
for user, count in assignees.items():
    for i in range(count):
        n += 1
        kind, tmpl = random.choice(task_types)
        title = tmpl.format(n=n, amt=random.randrange(400, 48000, 50), item=random.choice(items), days=random.randint(1, 10))
        created = base - timedelta(days=random.randint(0, 20), hours=random.randint(0, 9))
        tasks.append({
            "number": n,
            "title": title,
            "category": kind,
            "assignee": user,
            "state": "ASSIGNED",
            "priority": random.choice([1, 2, 3, 3, 3]),
            "createdDate": created.isoformat() + "Z",
            "fromUser": random.choice(["AHAMDAN", "RQASSIM", "NFARES", "TJABER"]),
            "detailsUrl": f"https://fusion.fabrikam.example/fscmUI/faces/FuseWelcome?task={n}",
        })
# two tasks that are not pending, to prove the filter
tasks.append({**tasks[0], "number": 1999, "title": "Old expense already approved", "state": "COMPLETED"})
tasks.append({**tasks[1], "number": 1998, "title": "Withdrawn requisition", "state": "WITHDRAWN"})
(DATA / "oracle_tasks_mock.json").write_text(json.dumps({"items": tasks}, indent=2), encoding="utf-8")

print(f"ok: {len(ia['departmentSites'])} department sites, {len(people)} people, {len(tasks)} mock tasks")
