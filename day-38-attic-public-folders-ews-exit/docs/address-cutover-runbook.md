# Runbook: move an intake address from a mail-enabled public folder to a shared mailbox

Example (fictional): `info@contoso-capital.example` on `\Intake\Info` → shared mailbox **Intake – Info**.
Run in Exchange Online PowerShell. Do it in a quiet hour; the gap between steps 4 and 5 should be minutes.

## Before the change window
1. Create the shared mailbox with a temporary address:
   `New-Mailbox -Shared -Name "Intake - Info" -Alias intake-info -PrimarySmtpAddress intake-info@contoso-capital.example`
2. Grant access: `Add-MailboxPermission "Intake - Info" -User <group> -AccessRights FullAccess -AutoMapping $false`
   and `Add-RecipientPermission "Intake - Info" -Trustee <group> -AccessRights SendAs` where people reply as info@.
3. Rebuild the team's routing as inbox rules on the shared mailbox (`New-InboxRule -Mailbox "Intake - Info" ...`)
   or as a Power Automate flow on the shared mailbox. Public folder rules do **not** move.
4. Copy history with your migration tool. **Check that the tool doesn't depend on EWS**, or finish before 1 April 2027.
5. Record the folder's current addresses: `Get-MailPublicFolder "\Intake\Info" | fl PrimarySmtpAddress,EmailAddresses`

## In the change window
6. Remove the address from the folder: `Disable-MailPublicFolder "\Intake\Info" -Confirm:$false`
7. Add it to the shared mailbox and make it primary:
   `Set-Mailbox "Intake - Info" -EmailAddresses @{add="SMTP:info@contoso-capital.example"}`
   (repeat for every proxy address from step 5).
8. Send a test from an external mailbox. Check routing, Send As, and the archive journal / capture for the new mailbox.

## After
9. Make the old folder read-only (see `lock-and-retention.md`).
10. Rollback: remove the address from the shared mailbox and `Enable-MailPublicFolder` with the saved addresses.

> Mail-enabled folders that go to a **Microsoft 365 Group** instead can use Microsoft's
> `LockAndSavePublicFolderProperties.ps1`, which moves the addresses to the group for you.
