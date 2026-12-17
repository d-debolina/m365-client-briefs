# REPLAY – allow the app to read meeting recordings/transcripts for a group of organisers. Sample, untested.
# Needs the MicrosoftTeams PowerShell module and a Teams admin. Replace the placeholders; no secrets in this file.
param([Parameter(Mandatory)][string]$AppId, [Parameter(Mandatory)][string]$OrganisersGroupId)
Connect-MicrosoftTeams
New-CsApplicationAccessPolicy -Identity "REPLAY-Recordings" -AppIds $AppId -Description "REPLAY copies recordings and transcripts to SharePoint"
Grant-CsApplicationAccessPolicy -PolicyName "REPLAY-Recordings" -Group $OrganisersGroupId -Rank 1
# Changes can take up to 30 minutes to apply. Check with: Get-CsApplicationAccessPolicy -Identity "REPLAY-Recordings"
