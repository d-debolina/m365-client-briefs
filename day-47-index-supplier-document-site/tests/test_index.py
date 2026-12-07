import csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_acceptance as ca  # noqa: E402


def rows(name):
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_twenty_views():
    assert len(rows("views.csv")) == 20


def test_every_content_type_column_is_a_site_column():
    cols = {c["InternalName"] for c in rows("site_columns.csv")}
    for ct in json.loads((ROOT / "data/content_types.json").read_text())["contentTypes"]:
        assert set(ct["columns"]) <= cols


def test_filtered_views_use_indexed_columns():
    indexed = {c["InternalName"] for c in rows("site_columns.csv") if c["Indexed"] == "Yes"} | {"ContentType"}
    for v in rows("views.csv"):
        for part in filter(None, v["Filter"].split(";")):
            field = part.split("=")[0].split("<")[0].split(">")[0]
            assert field in indexed, f"{v['ViewName']} filters on non-indexed {field}"


def test_confidential_pricing_is_not_visible_to_all_staff():
    assert ca.access("dev.s@tailspin.example", "Supplier Pricing", rows("test_users.csv"), rows("permissions_matrix.csv")) == "None"


def test_one_current_price_list_per_supplier():
    counts = ca.find(rows("pilot_documents.csv"), "Library=Supplier Pricing;IdxPriceStatus=Current;IdxDocType=Price list;per=SupplierID")
    assert set(counts.values()) == {1}


def test_naming_rule_catches_bad_name():
    assert not ca.NAME_RE.match("Price list FINAL (2).pdf")
    assert ca.NAME_RE.match("SUP-014_PRICE_ST-20431_2027-01-01_v1.pdf")


def test_checker_reports_the_one_bad_file():
    failed = [r for r in ca.run() if not r[4]]
    assert [r[0] for r in failed] == ["F04"]
