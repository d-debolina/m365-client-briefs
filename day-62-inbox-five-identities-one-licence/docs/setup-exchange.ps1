# Day 62 INBOX: one licensed user + four shared mailboxes (sample, untested; run in a trial tenant first)
# Needs: ExchangeOnlineManagement and Microsoft.Graph.Users modules, Exchange admin + User admin roles.
# All names and the domain are fictional.

$Domain   = "contoso-homes.example"
$Delegate = "maya.lee@$Domain"          # the ONE licensed user (Exchange Online Plan 1)
$Shared   = @("listings", "buyers", "sellers", "followup")

Connect-ExchangeOnline
Connect-MgGraph -Scopes "User.ReadWrite.All"

foreach ($alias in $Shared) {
    $addr = "$alias@$Domain"
    New-Mailbox -Shared -Name $alias -DisplayName "Contoso Homes – $alias" -PrimarySmtpAddress $addr

    # Full Access without auto-mapping (keeps Outlook tidy), plus Send As so mail comes FROM the shared address
    Add-MailboxPermission   -Identity $addr -User $Delegate -AccessRights FullAccess -AutoMapping $false
    Add-RecipientPermission -Identity $addr -Trustee $Delegate -AccessRights SendAs -Confirm:$false

    # Keep a copy of mail sent as the shared mailbox in the shared mailbox's own Sent Items
    Set-Mailbox -Identity $addr -MessageCopyForSentAsEnabled $true -MessageCopyForSendOnBehalfEnabled $true

    # A shared mailbox is never signed in to directly: block its account
    Update-MgUser -UserId $addr -AccountEnabled:$false
}

# DKIM: show the two CNAME values to create at the registrar, then enable signing once DNS has them
Get-DkimSigningConfig -Identity $Domain | Format-List Name, Enabled, Status, Selector1CNAME, Selector2CNAME
# Set-DkimSigningConfig -Identity $Domain -Enabled $true     # run after the CNAMEs resolve

# Check the result
Get-Mailbox -RecipientTypeDetails SharedMailbox | Format-Table PrimarySmtpAddress, ProhibitSendReceiveQuota
Get-RecipientPermission -Trustee $Delegate | Format-Table Identity, AccessRights
