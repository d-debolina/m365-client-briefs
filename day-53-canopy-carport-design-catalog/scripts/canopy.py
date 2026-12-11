"""CANOPY – carport design catalog helper (fictional data).

    python scripts/canopy.py samples    # -> data/designs.csv + data/originals/*.pdf (fictional)
    python scripts/canopy.py check      # -> out/tagging-report.md  (metadata QA before upload)
    python scripts/canopy.py previews   # -> out/previews/*.pdf + out/catalog-import.csv (customer-safe)

Originals and sealed drawings stay in the internal library. Customers only ever see the
watermarked previews and the customer-safe columns (no client name, no job number).
"""
import argparse, csv, io, pathlib, random, re, shutil, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "out"
TYPES = ["Single post", "Double post", "Four post", "Cantilever"]
REGIONS = ["Texas", "Oklahoma", "Louisiana", "New Mexico", "Arkansas", "Tennessee"]
FIELDS = ["design_id", "file_name", "type", "width_ft", "length_ft", "wind_mph", "ground_snow_psf",
          "region", "client", "job_number", "sealed"]
PUBLIC = ["design_id", "preview_file", "type", "size", "wind_mph", "ground_snow_psf", "region"]
WATERMARK = "PREVIEW · NOT FOR CONSTRUCTION"


def samples(n=30, pdfs=6, seed=52):
    from reportlab.lib.pagesizes import landscape, letter
    from reportlab.pdfgen import canvas
    rnd = random.Random(seed)
    clients = ["Fabrikam Shade Co.", "Northwind Carports", "Tailspin Structures", "Contoso Metal Buildings"]
    rows = []
    for i in range(1, n + 1):
        t = rnd.choice(TYPES)
        w = rnd.choice([12, 18, 20, 24, 30]) * (2 if t == "Four post" else 1)
        rows.append({"design_id": f"CP-{i:03d}", "file_name": f"CP-{i:03d}.pdf", "type": t,
                     "width_ft": w, "length_ft": rnd.choice([20, 21, 26, 31, 40]),
                     "wind_mph": rnd.choice([105, 115, 130, 140, 150]),
                     "ground_snow_psf": rnd.choice([0, 5, 10, 15, 20]),
                     "region": rnd.choice(REGIONS), "client": rnd.choice(clients),
                     "job_number": f"J-27-{1000 + i}", "sealed": rnd.choice(["Yes", "Yes", "No"])})
    # Mistakes we expect the QA check to catch
    rows[3]["type"] = "Cantilevered"
    rows[7]["wind_mph"] = ""
    rows[11]["job_number"] = "2027/115"
    rows[15]["region"] = "TX"
    rows[19]["file_name"] = rows[18]["file_name"]
    DATA.mkdir(exist_ok=True)
    with open(DATA / "designs.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, FIELDS); wr.writeheader(); wr.writerows(rows)
    od = DATA / "originals"; od.mkdir(exist_ok=True)
    for r in rows[:pdfs]:
        c = canvas.Canvas(str(od / r["file_name"]), pagesize=landscape(letter))
        W, H = landscape(letter)
        c.setFont("Helvetica-Bold", 18); c.drawString(40, H - 50, f"{r['design_id']} · {r['type']} carport (fictional sample)")
        c.setLineWidth(2); c.rect(120, 170, 420, 220)                      # roof outline
        for x in ([330] if r["type"] in ("Single post", "Cantilever") else [160, 500]):
            c.line(x, 170, x, 90)                                          # posts
        c.setFont("Helvetica", 11)
        c.drawString(120, 400, f"{r['width_ft']} ft x {r['length_ft']} ft · {r['wind_mph']} mph · {r['ground_snow_psf']} psf")
        c.rect(W - 230, 30, 200, 90)                                       # title block
        c.drawString(W - 222, 100, "Contoso Engineering (fictional)")
        c.drawString(W - 222, 82, f"Job {r['job_number']} · {r['client']}")
        c.drawString(W - 222, 64, "SEAL: P.E. #00000 (sample)" if r["sealed"] == "Yes" else "NOT SEALED")
        c.drawString(W - 222, 46, f"Region: {r['region']}")
        c.showPage(); c.save()
    return rows


def load():
    return list(csv.DictReader(open(DATA / "designs.csv", encoding="utf-8")))


def check(rows):
    issues, seen = [], {}
    for r in rows:
        rid = r["design_id"]
        if r["type"] not in TYPES:
            issues.append((rid, "type", f"'{r['type']}' is not one of {', '.join(TYPES)}"))
        for col in ("width_ft", "length_ft", "wind_mph", "ground_snow_psf"):
            if not re.fullmatch(r"\d+", r[col] or ""):
                issues.append((rid, col, "missing or not a whole number"))
        if r["wind_mph"].isdigit() and not 85 <= int(r["wind_mph"]) <= 200:
            issues.append((rid, "wind_mph", "outside 85–200 mph, check the drawing"))
        if r["region"] not in REGIONS:
            issues.append((rid, "region", f"'{r['region']}' – use the full state name from the choice list"))
        if not re.fullmatch(r"J-\d{2}-\d{4}", r["job_number"]):
            issues.append((rid, "job_number", f"'{r['job_number']}' doesn't match J-YY-NNNN"))
        if r["file_name"] in seen:
            issues.append((rid, "file_name", f"same file as {seen[r['file_name']]}"))
        seen.setdefault(r["file_name"], rid)
    return issues


def report(rows, issues):
    bad = {i[0] for i in issues}
    md = ["# Tagging report", "", f"{len(rows)} designs · {len(rows) - len(bad)} ready · {len(bad)} need fixing", "",
          "| Design | Column | Problem |", "|---|---|---|"] + [f"| {a} | `{b}` | {c} |" for a, b, c in issues]
    md += ["", "Fix these in the CSV (or in the library's grid view) before the batch goes to the customer catalog."]
    return "\n".join(md)


def watermark(src, dst):
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    reader, writer = PdfReader(str(src)), PdfWriter()
    for page in reader.pages:
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(w, h))
        c.setFillGray(0.5, 0.35); c.setFont("Helvetica-Bold", 40)
        c.saveState(); c.translate(w / 2, h / 2); c.rotate(30); c.drawCentredString(0, 0, WATERMARK); c.restoreState()
        c.setFillGray(1, 1); c.rect(w - 235, 25, 210, 100, stroke=0, fill=1)   # hide title block (job, client, seal)
        c.setFillGray(0, 1); c.setFont("Helvetica", 10); c.drawString(w - 222, 70, "Request this design via CANOPY")
        c.save(); buf.seek(0)
        page.merge_page(PdfReader(buf).pages[0]); writer.add_page(page)
    writer.add_metadata({"/Title": f"{src.stem} preview", "/Author": "", "/Subject": WATERMARK})
    with open(dst, "wb") as f:
        writer.write(f)
    flatten(dst)


def flatten(pdf, dpi=150):
    """Re-render each page as an image so the hidden title-block text is really gone.
    A white box over text only hides it: the text can still be selected or extracted."""
    if not shutil.which("pdftoppm"):
        print(f"WARNING: pdftoppm not found, {pdf.name} is NOT flattened (hidden text still extractable)")
        return False
    from reportlab.pdfgen import canvas
    from pypdf import PdfReader
    sizes = [(float(p.mediabox.width), float(p.mediabox.height)) for p in PdfReader(str(pdf)).pages]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), f"{tmp}/p"], check=True)
        pngs = sorted(pathlib.Path(tmp).glob("p*.png"))
        c = canvas.Canvas(str(pdf))
        for (w, h), png in zip(sizes, pngs):
            c.setPageSize((w, h)); c.drawImage(str(png), 0, 0, w, h); c.showPage()
        c.setTitle(f"{pdf.stem}"); c.setSubject(WATERMARK); c.save()
    return True


def previews(rows):
    bad = {i[0] for i in check(rows)}
    pd = OUT / "previews"; pd.mkdir(parents=True, exist_ok=True)
    public, made = [], 0
    for r in rows:
        if r["design_id"] in bad:
            continue
        src = DATA / "originals" / r["file_name"]
        pf = f"{r['design_id']}-preview.pdf"
        if src.exists():
            watermark(src, pd / pf); made += 1
        public.append({"design_id": r["design_id"], "preview_file": pf, "type": r["type"],
                       "size": f"{r['width_ft']} x {r['length_ft']} ft", "wind_mph": r["wind_mph"],
                       "ground_snow_psf": r["ground_snow_psf"], "region": r["region"]})
    with open(OUT / "catalog-import.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, PUBLIC); wr.writeheader(); wr.writerows(public)
    return public, made


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["samples", "check", "previews"]); a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    if a.cmd == "samples":
        print(f"{len(samples())} designs -> data/designs.csv, 6 PDFs -> data/originals/")
    elif a.cmd == "check":
        rows = load(); issues = check(rows)
        (OUT / "tagging-report.md").write_text(report(rows, issues), encoding="utf-8")
        print(f"{len(issues)} issues -> out/tagging-report.md")
    else:
        public, made = previews(load())
        print(f"{len(public)} rows -> out/catalog-import.csv, {made} watermarked previews -> out/previews/")


if __name__ == "__main__":
    main()
