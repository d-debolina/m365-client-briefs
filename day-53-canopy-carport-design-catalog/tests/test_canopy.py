import csv, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canopy  # noqa: E402

ROWS = canopy.load()
ISSUES = canopy.check(ROWS)


def test_check_finds_the_five_seeded_mistakes():
    assert {(i[0], i[1]) for i in ISSUES} == {("CP-004", "type"), ("CP-008", "wind_mph"), ("CP-012", "job_number"),
                                              ("CP-016", "region"), ("CP-020", "file_name")}


def test_catalog_import_has_no_internal_columns():
    canopy.previews(ROWS)
    with open(ROOT / "out" / "catalog-import.csv", encoding="utf-8") as f:
        header = next(csv.reader(f))
    assert "client" not in header and "job_number" not in header and "sealed" not in header


def test_rows_with_issues_are_held_back():
    public, _ = canopy.previews(ROWS)
    ids = {p["design_id"] for p in public}
    assert "CP-004" not in ids and len(public) == 25


def test_preview_has_no_extractable_text():
    from pypdf import PdfReader
    canopy.previews(ROWS)
    text = PdfReader(str(ROOT / "out" / "previews" / "CP-001-preview.pdf")).pages[0].extract_text() or ""
    assert "J-27-" not in text and "Fabrikam" not in text and "SEAL" not in text
