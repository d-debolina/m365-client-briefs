import copy, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "function"))
from stage_core import validate_plan, similarity_check, build_deck, brand_check, source_kind  # noqa: E402

RULES = json.loads((ROOT / "data/brand_rules.json").read_text())
PLAN = json.loads((ROOT / "data/slide_plan_sample.json").read_text())
SOURCES = {p.name: p.read_text() for d in ("knowledge", "confluence") for p in (ROOT / "data" / d).glob("*.md")}


def test_sample_plan_has_no_errors():
    assert not [i for i in validate_plan(PLAN, RULES) if i["severity"] == "error"]


def test_slide_without_source_stops_the_build():
    plan = copy.deepcopy(PLAN); plan["slides"][0]["sources"] = []
    assert any(i["rule"] == "no-source" for i in validate_plan(plan, RULES))


def test_source_kinds():
    assert source_kind("https://contoso.sharepoint.com/sites/Ops/x.docx", RULES) == "internal"
    assert source_kind("https://www.example-energy-news.test/outlook", RULES) == "external"
    assert source_kind("https://sub.example-content-farm.test/a", RULES) == "blocked"


def test_copied_quote_is_flagged():
    flags = similarity_check(PLAN, SOURCES)
    assert any(f["slide"] == 5 and "case-study" in f["source"] for f in flags)


def test_deck_builds_and_matches_brand():
    deck = build_deck(PLAN, RULES)
    assert deck[:2] == b"PK"  # .pptx is a zip
    assert brand_check(deck, RULES) == []
