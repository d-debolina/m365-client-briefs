import copy, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import settle  # noqa: E402

T = settle.load()


def levels(t):
    return {(r["level"], r["area"]) for r in settle.preflight(t)}


def test_business_standard_blocks_ca_and_intune():
    t = copy.deepcopy(T); t["planned_licence"] = "Microsoft 365 Business Standard"
    msgs = " ".join(r["msg"] for r in settle.preflight(t))
    assert "no Conditional Access" in msgs and "no Intune" in msgs


def test_sample_has_blockers():
    lv = levels(T)
    assert ("BLOCK", "identity") in lv and ("BLOCK", "phone") in lv and ("BLOCK", "devices") in lv


def test_fixed_config_has_no_blockers():
    t = copy.deepcopy(T)
    t["emergency_accounts"] = ["break1@fabrikamtax.onmicrosoft.com", "break2@fabrikamtax.onmicrosoft.com"]
    t["phone"]["carrier_account_docs"] = True
    for lt in t["laptops"]:
        lt["local_admin_known"] = True; lt["os"] = "Windows 11 Pro 24H2"
    assert not any(r["level"] == "BLOCK" for r in settle.preflight(t))


def test_dns_has_one_spf_and_dmarc_stage():
    rec = settle.dns_records(T, "quarantine")
    spf = [v for typ, h, v in rec if v.startswith("v=spf1")]
    assert len(spf) == 1 and "spf.protection.outlook.com" in spf[0] and "example-crm" in spf[0]
    assert any(h == "_dmarc" and "p=quarantine" in v for typ, h, v in rec)


def test_checklist_covers_every_user_and_laptop():
    md = settle.checklist(T)
    for u in T["users"]:
        assert f"{u['alias']}@{T['old_domain']}" in md
    for lt in T["laptops"]:
        assert lt["id"] in md


def test_handover_mentions_onedrive_links():
    assert "re-share old OneDrive links" in settle.handover(T)
