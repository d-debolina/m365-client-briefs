# Takeover order (lock-out safe)

1. Get control: sign in with a working Global Administrator (if none works: call Microsoft support for tenant recovery, with DNS proof of the domain)
2. Create breakglass1 + breakglass2 (cloud-only, *.onmicrosoft.com, no licence), register two FIDO2 passkeys each, test sign-in
3. Create pat.admin (separate admin account), register MFA, assign Global Administrator + Billing Administrator, test sign-in
4. Only now: remove Global Administrator and Billing Administrator from the leaver
5. Reset the setup account's password and remove its role, or delete it once nothing depends on it
6. Leaver: block sign-in, revoke sessions, convert mailbox to shared (delegate to the owner), then reclaim the licence
7. Create the new business email account the owner asked for; update job titles and phone numbers
8. Turn on sign-in alerts for the break-glass accounts; write down who holds the keys; diary a twice-yearly test
