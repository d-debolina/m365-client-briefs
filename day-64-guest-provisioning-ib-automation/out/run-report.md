# GUEST dry run – run-20261219T0600 (fictional tenant)

## Runbook 1 – guest provisioning
- 9 pending requests: 3 invite, 1 already exist, 3 rejected, 1 on hold, 1 duplicate
- Allow-list additions: tailspin.example

- `101` j.okafor@fabrikam.example → **invite** (GAL show) – Invitation created (no email; sponsor sends the redeem link)
- `102` m.rossi@fabrikam.example → **invite** (GAL hide) – Invitation created (no email; sponsor sends the redeem link)
- `103` sam@gmail.example → **reject**  – Domain gmail.example is restricted
- `104` p.nair@adatum.example → **existing** (GAL show) – Already in directory (Guest) – no invitation, GAL set
- `105` k.berg@northwind.example → **reject**  – Domain northwind.example is restricted
- `106` not-an-email → **reject**  – Not a valid email address
- `107` j.okafor@fabrikam.example → **skip**  – Same guest requested earlier in this run
- `108` t.ng@tailspin.example → **invite** (GAL hide) – Invitation created (no email; sponsor sends the redeem link)
- `110` e.chen@woodgrove.example → **hold**  – No sponsor – every guest needs an internal owner

## Runbook 2 – Information Barriers alignment
- 7 groups in the delta: 2 to change, 1 already aligned, 1 exceptions, 1 not authorised, 2 ignored

- Bridge Project – Fabrikam JV → **change** site IB Implicit->Open; group IB Implicit->Open; guest People Picker on; sharing Disabled->ExternalUserSharingOnly 
- Finance Close → **leave**  – Not authorised – stays Implicit
- All Staff Distribution → **ignore**  – Not a team
- Supplier Onboarding → **no-op**  – Already aligned
- Legal Matter 7 → **exception**  – Mode is Explicit – a person decides, the job never overrides it
- Old Pilot Team → **ignore**  – Group deleted
- Audit Room 2026 → **change** site IB Implicit->Open; group IB Implicit->Open; guest People Picker on; sharing Disabled->ExternalUserSharingOnly – requested ExternalUserAndGuestSharing is wider than the tenant – capped at ExternalUserSharingOnly

## Warnings
- none

Next delta link saved: `https://graph.microsoft.com/v1.0/groups/delta?$deltatoken=SAMPLE-TOKEN-2`
