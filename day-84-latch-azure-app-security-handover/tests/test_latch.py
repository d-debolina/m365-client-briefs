import json, csv, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import latch

vault = json.loads((ROOT / "data/keyvault-access-policies.json").read_text())
settings = json.loads((ROOT / "data/app-settings.json").read_text())
secrets = list(csv.DictReader(open(ROOT / "data/secrets-inventory.csv")))

def test_read_only_identity_gets_secrets_user():
    assert latch.role_for({"secrets": ["get", "list"]}) == "Key Vault Secrets User"

def test_writer_gets_officer_not_administrator():
    assert latch.role_for({"secrets": ["get", "list", "set"]}) == "Key Vault Secrets Officer"

def test_leaver_is_not_migrated():
    plan = {r["principal"]: r for r in latch.rbac_plan(vault)}
    assert plan["alex.former-dev@contoso.example"]["action"].startswith("do not migrate")

def test_inline_and_smtp_findings():
    kinds = {k for k, _, _ in latch.scan_settings(settings)}
    assert {"inline-secret", "smtp-basic-auth", "pinned-version"} <= kinds

def test_key_vault_references_are_not_inline():
    names = {n for k, n, _ in latch.scan_settings(settings) if k == "inline-secret"}
    assert "Storage__ConnectionString" not in names and "ConnectionStrings__Db" in names

def test_inline_secrets_rotate_first_and_everything_tested():
    plan = latch.rotation_plan(secrets)
    assert {plan[0]["name"], plan[1]["name"]} == {"DbPassword", "SmtpPassword"}
    assert all(r["test_first"] == "yes" for r in plan)
