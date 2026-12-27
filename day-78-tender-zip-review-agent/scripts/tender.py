"""TENDER teaching model: what the flow does with a tender ZIP, file by file.

naive_route()  = the client's current flow: every extracted entry goes straight to the prompt.
fixed_route()  = skip folders, open nested ZIPs, convert Word/Excel to PDF, split long PDFs, then review.
combine()      = ONE tender-level review from the per-file JSON (addenda override the original).
rfq_drafts()   = only after a human approves; drafts are written, never sent.
Prompt limits modelled (Microsoft Learn, checked 27 Dec 2026): PDF/PNG/JPG only (Word/Excel need code
interpreter), under 25 MB, fewer than 50 pages. The review itself is a keyword stand-in for the AI prompt.
Usage: python scripts/tender.py [--approved]
"""
import io, re, csv, sys, json, zipfile, pathlib
from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
ROOT = pathlib.Path(__file__).resolve().parents[1]
ZIP = ROOT / "data" / "tender-RCH-2027-014.zip"
TRADES = ["concrete", "structural steel", "electrical", "plumbing", "roofing", "glazing", "landscaping"]
PROMPT_TYPES, MAX_PAGES, MAX_MB, PART = {".pdf", ".png", ".jpg", ".jpeg"}, 50, 25, 40

def extract(data, prefix=""):
    """Like SharePoint 'Extract folder': one BlobMetadata-style item per entry, folders included."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return [dict(Id=f"id-{abs(hash(prefix + i.filename)) % 10**6}", Name=pathlib.PurePath(i.filename).name,
                     Path=prefix + i.filename, IsFolder=i.is_dir(), Size=i.file_size,
                     content=None if i.is_dir() else z.read(i)) for i in z.infolist()]

def ext(item): return pathlib.PurePath(item["Name"]).suffix.lower()
def pages(item): return len(PdfReader(io.BytesIO(item["content"])).pages) if ext(item) == ".pdf" else 1

def text_of(item, page_range=None):
    e = ext(item); b = io.BytesIO(item["content"])
    if e == ".pdf":
        r = PdfReader(b); rng = page_range or range(len(r.pages))
        return "\n".join(r.pages[p].extract_text() or "" for p in rng)
    if e == ".docx": return "\n".join(p.text for p in Document(b).paragraphs)
    if e == ".xlsx": return "\n".join(" ".join(str(c) for c in row if c is not None) for row in load_workbook(b).active.iter_rows(values_only=True))
    return ""

def prompt_accepts(item):
    if item["IsFolder"]: return False, "folder entry, not a file"
    if ext(item) == ".zip": return False, "nested ZIP, never opened"
    if ext(item) not in PROMPT_TYPES: return False, f"{ext(item)} not accepted by the prompt (PDF/PNG/JPG only)"
    if item["Size"] > MAX_MB * 1024 * 1024: return False, "over 25 MB"
    if pages(item) >= MAX_PAGES: return False, f"{pages(item)} pages (limit: fewer than {MAX_PAGES})"
    return True, "reviewed"

def review(name, text):
    """Stand-in for the per-document prompt. Returns the same JSON shape as prompts/per-document-review.md."""
    t = text.lower(); dates = re.findall(r"closing date[^0-9]*(\d{4}-\d{2}-\d{2})", t)
    risks = [r for k, r in (("liquidated damages", "Liquidated damages apply"), ("retention", "Retention held"),
                            ("hold point", "Engineer hold point before pour"), ("asbestos", "Asbestos mentioned – confirm status"),
                            ("warranty", "Long warranty required")) if k in t]
    return dict(document=name, is_addendum="addendum" in t, closing_date=dates[-1] if dates else None,
                trades=[tr for tr in TRADES if tr in t], risks=risks)

def naive_route(items):
    manifest, reviews = [], []
    for it in items:
        ok, why = prompt_accepts(it)
        manifest.append(dict(path=it["Path"], reached_review="yes" if ok else "NO", reason=why))
        if ok: reviews.append(review(it["Path"], text_of(it)))
    return manifest, reviews

def fixed_route(items, depth=0):
    manifest, reviews = [], []
    for it in items:
        if it["IsFolder"]:
            manifest.append(dict(path=it["Path"], reached_review="skipped", reason="folder entry (filtered on IsFolder)")); continue
        if ext(it) == ".zip" and depth == 0:
            m, r = fixed_route(extract(it["content"], it["Path"] + "/"), depth + 1)
            manifest.append(dict(path=it["Path"], reached_review="expanded", reason=f"nested ZIP opened ({len(m)} entries)"))
            manifest += m; reviews += r; continue
        if ext(it) in (".docx", ".xlsx"):
            reviews.append(review(it["Path"], text_of(it)))
            manifest.append(dict(path=it["Path"], reached_review="yes", reason="converted to PDF first")); continue
        n = pages(it)
        if n >= MAX_PAGES:
            parts = [range(s, min(s + PART, n)) for s in range(0, n, PART)]
            merged = review(it["Path"], "\n".join(text_of(it, p) for p in parts))
            reviews.append(merged)
            manifest.append(dict(path=it["Path"], reached_review="yes", reason=f"{n} pages, reviewed in {len(parts)} parts")); continue
        ok, why = prompt_accepts(it)
        manifest.append(dict(path=it["Path"], reached_review="yes" if ok else "NO", reason=why))
        if ok: reviews.append(review(it["Path"], text_of(it)))
    return manifest, reviews

def combine(reviews):
    base = [r for r in reviews if not r["is_addendum"]]; adds = [r for r in reviews if r["is_addendum"]]
    closing = next((r["closing_date"] for r in reversed(adds) if r["closing_date"]), None) or \
              next((r["closing_date"] for r in base if r["closing_date"]), None)
    trades = sorted({t for r in reviews for t in r["trades"]})
    risks = sorted({x for r in reviews for x in r["risks"]})
    return dict(tender="RCH-2027-014", documents_reviewed=len(reviews), closing_date=closing,
                closing_date_source="addendum" if any(r["closing_date"] for r in adds) else "invitation",
                trades=trades, risks=risks, status="Awaiting estimator review")

def rfq_drafts(summary, approved):
    if not approved: return []
    subs = {r["trade"]: r for r in csv.DictReader(open(ROOT / "data" / "subcontractors.csv"))}
    return [dict(trade=t, to=subs[t]["contact"], company=subs[t]["company"], status="DRAFT – not sent",
                 subject=f"RFQ: {t} package – {summary['tender']} – quotes due 5 days before {summary['closing_date']}")
            for t in summary["trades"] if t in subs]

def run(approved=False):
    items = extract(ZIP.read_bytes()); out = ROOT / "out"; out.mkdir(exist_ok=True)
    naive_m, _ = naive_route(items); fixed_m, reviews = fixed_route(items)
    summary = combine(reviews)
    if approved: summary["status"] = "Approved – RFQ drafts ready, nothing sent"
    rfqs = rfq_drafts(summary, approved)
    for name, rows in (("manifest-naive.csv", naive_m), ("manifest-fixed.csv", fixed_m)):
        with open(out / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["path", "reached_review", "reason"]); w.writeheader(); w.writerows(rows)
    (out / "tender-review.json").write_text(json.dumps(summary, indent=2))
    (out / "rfq-drafts.json").write_text(json.dumps(rfqs, indent=2))
    return naive_m, fixed_m, reviews, summary, rfqs

if __name__ == "__main__":
    n, f, r, s, q = run("--approved" in sys.argv)
    print(f"naive flow: {sum(x['reached_review'] == 'yes' for x in n)} of {len(n)} entries reached the AI review")
    print(f"fixed flow: {len(r)} documents reviewed, 1 tender review, closing {s['closing_date']} ({s['closing_date_source']})")
    print(f"trades: {', '.join(s['trades'])}\nstatus: {s['status']} · RFQ drafts: {len(q)}")
