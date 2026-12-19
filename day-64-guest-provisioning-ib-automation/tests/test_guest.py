import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import guest


def actions(plan, field="RequestID"):
    return {str(r[field]): r["Action"] for r in plan}


def test_guest_decisions():
    gplan, _, _, _ = guest.main()
    a = actions(gplan)
    assert a["101"] == "invite"
    assert a["102"] == "invite"          # trimmed and lower-cased
    assert a["103"] == "reject"          # restricted consumer domain
    assert a["104"] == "existing"        # already a guest: no second invitation
    assert a["105"] == "reject"          # restricted competitor
    assert a["106"] == "reject"          # not an email
    assert a["107"] == "skip"            # same guest twice in one run
    assert a["110"] == "hold"            # no sponsor
    assert "109" not in a                # completed rows are never touched


def test_allow_list_only_adds_missing_approved_domains():
    _, adds, _, _ = guest.main()
    assert adds == ["tailspin.example"]


def test_idempotency_key_is_stable():
    assert guest.key("101", " J.Okafor@Fabrikam.example") == guest.key("101", "j.okafor@fabrikam.example")


def test_site_decisions():
    _, _, splan, _ = guest.main()
    a = actions(splan, "Group")
    assert a["Bridge Project – Fabrikam JV"] == "change"
    assert a["Finance Close"] == "leave"
    assert a["Supplier Onboarding"] == "no-op"
    assert a["Legal Matter 7"] == "exception"
    assert a["All Staff Distribution"] == "ignore"


def test_sharing_capped_at_tenant_and_group_aligned():
    _, _, splan, _ = guest.main()
    audit = next(r for r in splan if r["Group"] == "Audit Room 2026")
    assert "capped at ExternalUserSharingOnly" in audit["Message"]
    assert "group IB Implicit->Open" in audit["Changes"]
