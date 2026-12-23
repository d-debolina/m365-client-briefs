# What a read-only seat could not show

| Gap | Why | What we did instead |
|---|---|---|
| Mailbox inbox rules | Get-InboxRule doesn't work for Global Reader or View-Only Organization Management | Client admin runs it; mark as client-supplied |
| Microsoft Secure Score in the Defender portal | Global Reader can't see Secure Score there | Client admin screenshot, or a Security Reader assignment |
| Last successful sign-in | Needs Entra ID P1/P2 and AuditLog.Read.All | If unlicensed: sign-in logs (7 days on free) or client statement |
| Secret values, data contents, inside VMs | Reader roles never show them, by design | Client confirms rotation dates and where sensitive data lives |
| Proof that a restore works | Backup Reader shows coverage, not a successful restore | Ask for the last restore test, or recommend one |
| OneDrive admin centre | Doesn't support Global Reader | Use SharePoint settings (same tenant setting) or the client's admin |
