import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import crate


def run():
    return crate.main()


def test_blocking_types_found():
    _, types, _, _, _ = run()
    blocked = {t["column"] for t in types if t["severity"] == "block"}
    assert blocked == {"Logo", "Notes"}


def test_unique_index_needs_alternate_key():
    _, types, _, _, _ = run()
    sku = next(t for t in types if t["column"] == "SKU")
    assert "alternate key" in sku["note"]


def test_data_issues():
    _, _, _, issues, _ = run()
    text = " ".join(m for _, _, m in issues)
    assert "duplicate CustomerCode 'C0004'" in text
    assert "missing OrderID 999" in text
    assert "outside the Float range" in text
    assert "ORD-000045" in text


def test_every_rule_has_a_home():
    _, _, rules, _, _ = run()
    assert not [r for r in rules if r["power_platform_home"].startswith("UNMAPPED")]


def test_reconciliation_skips_orphans():
    _, _, _, _, recon = run()
    d = dict(recon)
    assert d["orders"] == 120
    assert d["products (loadable)"] == 14
