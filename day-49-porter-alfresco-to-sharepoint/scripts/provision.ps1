# PORTER: provision the target before a wave (PnP.PowerShell 3.x, app-only with a certificate).
# Fictional tenant: contoso.sharepoint.com. Run once per site; safe to re-run.
param(
  [string]$Site = "https://contoso.sharepoint.com/sites/finance",
  [string]$ClientId = "<app-client-id>",          # Entra app registration (Sites.FullControl.All, app-only)
  [string]$Tenant = "contoso.onmicrosoft.com",
  [string]$CertPath = ".\porter.pfx"
)
Connect-PnPOnline -Url $Site -ClientId $ClientId -Tenant $Tenant -CertificatePath $CertPath

$map = Import-Csv "..\data\content_model_map.csv" | Where-Object { $_.sp_column -and $_.sp_column -notlike "(*" -and $_.sp_column -ne "Title" }
foreach ($m in $map) {
  if (-not (Get-PnPField -Identity $m.sp_column -ErrorAction SilentlyContinue)) {
    switch -Wildcard ($m.sp_type) {
      "Date"       { Add-PnPField -DisplayName $m.sp_column -InternalName $m.sp_column -Type DateTime -Group "PORTER" | Out-Null }
      "Choice*"    { $choices = ($m.sp_type -replace '.*\((.*)\).*','$1').Split(",").Trim()
                     Add-PnPField -DisplayName $m.sp_column -InternalName $m.sp_column -Type Choice -Choices $choices -Group "PORTER" | Out-Null }
      "Managed*"   { Add-PnPTaxonomyField -DisplayName $m.sp_column -InternalName $m.sp_column -TermSetPath "Finance|Cost centres" -Group "PORTER" | Out-Null }
      default      { Add-PnPField -DisplayName $m.sp_column -InternalName $m.sp_column -Type Text -Group "PORTER" | Out-Null }
    }
  }
}
# Content type and library settings (decide versions BEFORE importing: imported versions count toward the limit)
$ct = Get-PnPContentType -Identity "Finance Document" -ErrorAction SilentlyContinue
if (-not $ct) { $ct = Add-PnPContentType -Name "Finance Document" -Group "PORTER" -ParentContentType (Get-PnPContentType -Identity "Document") }
Add-PnPFieldToContentType -Field "CostCentre" -ContentType "Finance Document" -Required -ErrorAction SilentlyContinue
Add-PnPContentTypeToList -List "Documents" -ContentType "Finance Document" -DefaultContentType -ErrorAction SilentlyContinue
Set-PnPList -Identity "Documents" -EnableVersioning $true -MajorVersions 500

# Groups from authority_map.csv
Import-Csv "..\data\authority_map.csv" | Where-Object { $_.kind -ne "user" -and $_.sharepoint_principal -like "Finance*" } | ForEach-Object {
  if (-not (Get-PnPGroup -Identity $_.sharepoint_principal -ErrorAction SilentlyContinue)) {
    New-PnPGroup -Title $_.sharepoint_principal | Out-Null
    Set-PnPGroupPermissions -Identity $_.sharepoint_principal -AddRole ($_.kind) | Out-Null
  }
}
Write-Host "Target ready: $Site"
