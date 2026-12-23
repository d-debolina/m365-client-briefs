# Technical brief (fictional tenant: Fabrikam)

Read-only review · Reader, Security Reader, Backup Reader on 2 subscriptions · Global Reader in Microsoft 365

## Counts

Critical: 3 · High: 11 · Medium: 4 · Low: 1

## Fix first

1. **Inactive account is Owner of sub-prod** — Confirm with the business owner, then remove the assignment at mg-fabrikam (removing it at the subscription won't work if it is inherited). (F01)
2. **Port 3389 open to the internet on vm-app01** — Remove the rule; use Azure Bastion or just-in-time access. (F02)
3. **Port 1433 open to the internet on vm-test02** — Remove the rule; use Azure Bastion or just-in-time access. (F03)
4. **User-consented app 'PDF Merge Online' can read mail and all files** — Revoke the grant; set user consent to 'verified publishers, low-risk permissions' and turn on admin consent requests. (F04)
5. **Key Vault purge protection off (kv-fabrikam-app)** — Turn the setting on (purge protection can't be turned off again). (F05)

## Hand-checked

- sub-prod role assignments at management-group scope (F01, F10)
- vm-app01 NSG effective rules

## Limits

See `blind-spots.md`. Nothing was changed, scanned or probed.
