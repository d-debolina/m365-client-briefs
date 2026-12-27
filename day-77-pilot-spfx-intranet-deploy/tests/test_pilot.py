import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import pilot

def g(): return dict(pilot.run())

def test_test_tenant_first_passes():
    assert g()["Test tenant first"] == []

def test_live_without_whatif_is_caught():
    assert g()["-WhatIf before every live run"] == ["prod/07-Folders: live run without a -WhatIf preview"]

def test_every_prod_run_has_go_ahead():
    assert g()["Written go-ahead for prod"] == []

def test_unapproved_site_grant_is_caught():
    i = g()["Sites.Selected only on approved sites"]
    assert len(i) == 1 and "/sites/cpg-hr" in i[0]

def test_reconcile_finds_the_four_broken_files():
    i = g()["Migration reconcile"]
    assert len(i) == 4
    assert any("missing" in x for x in i) and any("version history" in x for x in i)
    assert any("author" in x for x in i) and any("retention label" in x for x in i)

def test_missing_and_expired_clearances():
    i = g()["Agent access from dated clearances"]
    assert len(i) == 2 and any("expired" in x for x in i) and any("no approved" in x for x in i)
