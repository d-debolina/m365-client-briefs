import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from reconcile import load, reconcile
from evidence_name import evidence_name

R = reconcile(*load())

def test_owner_name_formats_count_as_agreement():
    assert R[("APR-2701", "owner_of_record")]["status"] == "accepted"

def test_small_site_area_difference_is_within_tolerance():
    r = R[("APR-2701", "site_area_acres")]; assert r["status"] == "accepted" and r["source_id"] == "CPA"

def test_building_area_conflict_goes_to_a_person():
    assert R[("APR-2702", "building_area_sf")]["reason"] == "sources disagree"

def test_missing_required_field_is_never_guessed():
    assert R[("APR-2703", "zoning")] == {"status": "exception", "reason": "missing in every source", "candidates": []}

def test_impossible_date_with_low_confidence_is_flagged():
    assert R[("APR-2703", "last_sale_date")]["reason"] == "low confidence or invalid value"

def test_year_built_mismatch_is_an_exception():
    assert R[("APR-2704", "year_built")]["status"] == "exception"

def test_optional_missing_field_is_skipped_quietly():
    assert ("APR-2702", "last_sale_price") not in R

def test_naming_convention_strips_unsafe_characters():
    assert evidence_name("APR-2701", "REC", "deed copy#1", "2027-05-20") == "Evidence/APR-2701/APR-2701_REC_deed-copy1_2027-05-20.pdf"
