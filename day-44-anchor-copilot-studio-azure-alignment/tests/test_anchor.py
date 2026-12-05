import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import anchor_gap_check as g
import subnet_size as s

CHECKS = g.load_checks()


def test_24_checks_unique_ids():
    ids = [c["id"] for c in CHECKS]
    assert len(ids) == 24 and len(set(ids)) == 24


def test_fabrikam_has_three_controls_in_place():
    cur = json.loads((ROOT / "data" / "fabrikam_current_state.json").read_text())
    assert len(g.gaps(CHECKS, cur)) == 21


def test_all_target_values_pass():
    cur = {c["id"]: c["target"] for c in CHECKS}
    cur["E08"] = "/26"
    assert g.gaps(CHECKS, cur) == []


def test_public_websites_is_a_gap():
    e12 = next(c for c in CHECKS if c["id"] == "E12")
    assert not g.passes(e12, "sharepoint,public-websites")
    assert g.passes(e12, "sharepoint")


def test_high_gaps_sorted_first():
    cur = json.loads((ROOT / "data" / "fabrikam_current_state.json").read_text())
    sev = [x["severity"] for x in g.gaps(CHECKS, cur)]
    assert sev == sorted(sev, key=lambda v: g.ORDER[v])


def test_learn_example_four_prod_envs_is_slash_25():
    # Learn: 4 x 30 + 5 = 125 IPs -> /25 (without growth headroom)
    assert s.cidr_for(4 * 30 + 5) == 25


def test_learn_example_twenty_nonprod_is_slash_24():
    assert s.cidr_for(20 * 10 + 5) == 24


def test_one_prod_with_growth():
    assert s.needed_ips(1, 0) == 50 and s.cidr_for(50) == 26
