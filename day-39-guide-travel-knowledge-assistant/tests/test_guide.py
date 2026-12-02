import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from guide import search, rrf
from expert_finder import experts

def test_role_trim_hides_commission_from_advisors():
    assert "C010" not in [c["chunk_id"] for c in search("2027 commission override rates", "advisor")]

def test_senior_advisor_sees_commission():
    assert search("2027 commission override rates", "senior_advisor")[0]["chunk_id"] == "C010"

def test_newer_supplier_email_beats_old_publication():
    ids = [c["chunk_id"] for c in search("Maison Lumiere rooftop terrace summer", "advisor")]
    assert "C001" in ids and ("C009" not in ids or ids.index("C001") < ids.index("C009"))

def test_old_publication_is_flagged_stale():
    hits = {c["chunk_id"]: c for c in search("Maison Lumiere rooftop summer view", "advisor", top=13)}
    assert hits["C009"]["stale"] is True

def test_rrf_rewards_agreement():
    a = [{"chunk_id": "x"}, {"chunk_id": "y"}]; b = [{"chunk_id": "x"}]
    s = rrf(a, b); assert s["x"] > s["y"]

def test_expert_finder_top_for_maison_lumiere():
    assert experts("Maison Lumiere")[0][0] == "Chloe Marchetti"
