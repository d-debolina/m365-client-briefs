import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import wrench_rules as w

CATS = w.load_csv("categories.csv")
RULES = w.load_rules()


def test_parse_qr_valid_and_invalid():
    assert w.parse_qr("WRENCH|S03|A-0012") == {"site_id": "S03", "asset_id": "A-0012"}
    assert w.parse_qr("https://example.com/not-ours") is None


def test_classify_examples():
    assert w.classify("Tap leaking in the washroom", CATS)[0] == "PLB"
    assert w.classify("Exposed wires and sparks", CATS)[0] == "SAF"


def test_unclassified_goes_to_human():
    assert w.classify("Something odd happened", CATS) == ("UNC", 0)


def test_approval_tiers():
    assert w.route_approval(120, "ELE", RULES).startswith("Auto-approve")
    assert w.route_approval(4000, "HVA", RULES) == "Facilities manager"
    assert w.route_approval(38000, "CAP", RULES) == "Capital projects board"


def test_safety_always_urgent():
    assert w.route_approval(50000, "SAF", RULES).startswith("Urgent")


def test_duplicates_found():
    dups = w.find_duplicates(w.load_csv("requests.csv"), 7, 0.5)
    assert ("REQ-0041", "REQ-0005") in dups or any(a in ("REQ-0041", "REQ-0042") for a, _ in dups)


def test_sla_due_safety_is_four_hours():
    due = w.sla_due("2026-11-02T08:00", "SAF", CATS)
    assert due.isoformat(timespec="minutes") == "2026-11-02T12:00"
