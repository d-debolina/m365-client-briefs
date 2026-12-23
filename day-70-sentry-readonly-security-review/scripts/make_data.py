"""Create fictional read-only exports for Day 70 SENTRY (run once; output is committed).

Shapes follow what the real exports look like (Defender for Cloud CSV, Azure Resource Graph results,
Microsoft Graph JSON), trimmed to the columns the review uses. Every name, ID and IP is invented.
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"
D.mkdir(exist_ok=True)


def write(name, header, rows):
    with open(D / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


write("defender-recommendations.csv",
      ["subscription", "resource", "recommendation", "severity", "state"],
      [("sub-prod", "stfabrikamdocs", "Storage accounts should prevent shared key access", "Medium", "Unhealthy"),
       ("sub-prod", "kv-fabrikam-app", "Key vaults should have deletion protection enabled", "Medium", "Unhealthy"),
       ("sub-prod", "vm-app01", "Management ports of virtual machines should be protected with just-in-time network access control", "High", "Unhealthy"),
       ("sub-prod", "vm-app01", "Machines should have a vulnerability assessment solution", "Medium", "Unhealthy"),
       ("sub-prod", "sql-fabrikam", "Azure SQL Database should be running TLS version 1.2 or newer", "Medium", "Healthy"),
       ("sub-dev", "vm-test02", "Management ports should be closed on your virtual machines", "Medium", "Unhealthy"),
       ("sub-dev", "app-fabrikam-dev", "App Service apps should only be accessible over HTTPS", "Medium", "Healthy"),
       ("sub-prod", "sub-prod", "A maximum of 3 owners should be designated for your subscription", "High", "Unhealthy")])

write("arg-role-assignments.csv",
      ["scope", "role", "principal", "principal_type", "inherited_from", "last_signin_days"],
      [("sub-prod", "Owner", "it.lead@fabrikam.example", "User", "", 2),
       ("sub-prod", "Owner", "contractor.old@fabrikam.example", "User", "mg-fabrikam", 190),
       ("sub-prod", "Owner", "finance.director@fabrikam.example", "User", "", 41),
       ("sub-prod", "Owner", "svc-deploy", "ServicePrincipal", "", ""),
       ("sub-prod", "Contributor", "dev.team", "Group", "", ""),
       ("sub-dev", "Owner", "it.lead@fabrikam.example", "User", "", 2),
       ("sub-dev", "Contributor", "guest.agency@partner.example", "User (guest)", "", 120)])

write("arg-network-exposure.csv",
      ["subscription", "nsg", "rule", "port", "source", "attached_to", "public_ip"],
      [("sub-prod", "nsg-app01", "Allow-RDP", "3389", "*", "vm-app01", "203.0.113.10"),
       ("sub-prod", "nsg-web", "Allow-HTTPS", "443", "*", "agw-fabrikam", "203.0.113.20"),
       ("sub-dev", "nsg-test02", "Allow-SSH", "22", "198.51.100.0/24", "vm-test02", "203.0.113.30"),
       ("sub-dev", "nsg-test02", "Allow-SQL", "1433", "*", "vm-test02", "203.0.113.30")])

write("arg-storage.csv",
      ["subscription", "account", "allow_blob_public_access", "allow_shared_key", "min_tls", "https_only", "public_network"],
      [("sub-prod", "stfabrikamdocs", "false", "true", "TLS1_2", "true", "Enabled"),
       ("sub-prod", "stfabrikambackup", "false", "false", "TLS1_2", "true", "Disabled"),
       ("sub-dev", "stfabrikamdev", "true", "true", "TLS1_0", "true", "Enabled")])

write("arg-keyvault-backup-locks.csv",
      ["subscription", "resource", "kind", "check", "value"],
      [("sub-prod", "kv-fabrikam-app", "keyvault", "soft_delete", "true"),
       ("sub-prod", "kv-fabrikam-app", "keyvault", "purge_protection", "false"),
       ("sub-prod", "vm-app01", "vm", "backup_protected", "true"),
       ("sub-prod", "sql-fabrikam", "sql", "backup_retention_days", "7"),
       ("sub-prod", "rsv-fabrikam", "recovery_vault", "soft_delete", "Enabled"),
       ("sub-prod", "rsv-fabrikam", "recovery_vault", "immutability", "Disabled"),
       ("sub-prod", "rg-prod-core", "resource_group", "delete_lock", "false"),
       ("sub-dev", "vm-test02", "vm", "backup_protected", "false")])

write("entra-users.csv",
      ["upn", "type", "enabled", "admin_roles", "mfa_registered", "last_successful_signin_days", "note"],
      [("it.lead@fabrikam.example", "Member", "true", "Global Administrator", "true", 1, ""),
       ("ceo@fabrikam.example", "Member", "true", "Global Administrator", "true", 3, "Daily-use account"),
       ("bg-admin-01@fabrikam.example", "Member", "true", "Global Administrator", "true", 200, "Break-glass"),
       ("office.manager@fabrikam.example", "Member", "true", "", "false", 1, ""),
       ("sales.rep@fabrikam.example", "Member", "true", "", "true", 2, ""),
       ("left.in.march@fabrikam.example", "Member", "true", "", "false", 270, "Left the company"),
       ("scanner@fabrikam.example", "Member", "true", "", "false", 0, "Shared scan-to-email account"),
       ("guest.agency@partner.example", "Guest", "true", "", "unknown", 120, "")])

json.dump({"securityDefaultsEnabled": False, "policies": [
    {"name": "CA01 Require MFA for all users", "state": "enabled", "includeUsers": ["All"],
     "excludeUsers": ["bg-admin-01@fabrikam.example", "scanner@fabrikam.example"], "grant": ["mfa"]},
    {"name": "CA02 Block legacy authentication", "state": "enabledForReportingButNotEnforced",
     "includeUsers": ["All"], "excludeUsers": [], "grant": ["block"]},
    {"name": "CA03 Require MFA for admins", "state": "enabled", "includeRoles": ["Global Administrator"],
     "excludeUsers": ["bg-admin-01@fabrikam.example"], "grant": ["mfa"]}]},
    open(D / "conditional-access.json", "w"), indent=2)

json.dump({"source": "Microsoft Graph / admin centres, read with Global Reader",
           "sharepoint": {"sharingCapability": "ExternalUserAndGuestSharing", "defaultSharingLinkType": "AnonymousAccess",
                          "anonymousLinkExpirationInDays": 0},
           "exchange": {"outboundSpamAutoForwardingMode": "On", "mailboxesWithForwardingSmtpAddress": ["sales.rep@fabrikam.example"]},
           "auditLog": {"unifiedAuditLogIngestionEnabled": True},
           "appConsent": {"usersCanConsentToApps": True,
                          "riskyGrants": [{"app": "PDF Merge Online", "permissions": ["Mail.Read", "Files.ReadWrite.All"], "consentType": "Principal"}]}},
          open(D / "m365-settings.json", "w"), indent=2)

json.dump({"source": "client admin (not visible to Global Reader)", "secureScorePercent": 41,
           "inboxRulesForwardingExternally": [{"mailbox": "office.manager@fabrikam.example", "rule": "fwd to personal", "to": "external"}]},
          open(D / "client-supplied.json", "w"), indent=2)
print("sample data written")
