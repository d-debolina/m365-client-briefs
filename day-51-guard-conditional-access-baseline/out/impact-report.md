# GUARD impact report (simulated)

Sample sign-ins replayed against the policies in `policies/`. Report-only and disabled policies are
evaluated as if they were on, so you can see who would break *before* anyone does.

## Per policy

| Policy | State | Applies to | Would block | Would need a stronger method |
|---|---|---|---|---|
| CA000-Global-BaseProtection-AllApps-AnyPlatform-BlockLegacyAuth | enabledForReportingButNotEnforced | 2 | 2 | 0 |
| CA001-Global-BaseProtection-AllApps-AnyPlatform-RequireMFA | enabledForReportingButNotEnforced | 13 | 0 | 4 |
| CA002-Admins-IdentityProtection-AllApps-AnyPlatform-RequirePhishingResistantMFA | enabledForReportingButNotEnforced | 3 | 0 | 2 |
| CA003-Global-AttackSurface-AllApps-AnyPlatform-BlockDeviceCodeFlow | enabledForReportingButNotEnforced | 1 | 1 | 0 |
| CA004-Global-IdentityProtection-RegisterSecurityInfo-RequireMFA | disabled | 1 | 0 | 1 |
| CA005-Guests-BaseProtection-AllApps-AnyPlatform-RequireMFA | enabledForReportingButNotEnforced | 2 | 0 | 1 |
| CA006-Global-IdentityProtection-AllApps-AnyPlatform-HighRiskSignInRequireMFA | disabled | 1 | 0 | 0 |

## Sign-ins that would break

| Sign-in | User | App | Policy | Outcome |
|---|---|---|---|---|
| S01 | it.lead@contoso-guard.example | Azure portal | CA002 | NEEDS Phishing-resistant MFA (has only authenticator) |
| S02 | it.lead@contoso-guard.example | Office 365 | CA002 | NEEDS Phishing-resistant MFA (has only authenticator) |
| S07 | sales.rep@contoso-guard.example | Exchange Online | CA000 | BLOCK |
| S08 | new.starter@contoso-guard.example | Office 365 | CA001 | NEEDS MFA (no method registered) |
| S09 | new.starter@contoso-guard.example | My Security Info | CA004 | NEEDS MFA (no method registered) |
| S10 | scanner@contoso-guard.example | Exchange Online | CA000 | BLOCK |
| S10 | scanner@contoso-guard.example | Exchange Online | CA001 | NEEDS MFA (no method registered) |
| S12 | room.boardroom@contoso-guard.example | Microsoft Teams | CA001 | NEEDS MFA (no method registered) |
| S13 | finance.mgr@contoso-guard.example | Microsoft Azure CLI | CA003 | BLOCK |
| S15 | auditor@northwind.example | SharePoint Online | CA001 | NEEDS MFA (no method registered) |
| S15 | auditor@northwind.example | SharePoint Online | CA005 | NEEDS MFA (no method registered) |

Sign-ins no policy applies to: S11, S16 (expected only for break-glass and excluded service accounts).
