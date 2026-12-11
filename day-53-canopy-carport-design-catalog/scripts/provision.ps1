<#
CANOPY – provision the internal library and the customer catalog with PnP PowerShell.
Sample only (untested). Run in PowerShell 7 with PnP.PowerShell and your own Entra app registration:
  Connect-PnPOnline -Url https://contoso.sharepoint.com/sites/engineering -Interactive -ClientId <your-app-id>
Fictional tenant. Review every line before running it against a real tenant.
#>
param(
  [string]$InternalSite = "https://contoso.sharepoint.com/sites/engineering",
  [string]$CatalogSite  = "https://contoso.sharepoint.com/sites/carport-catalog",
  [string]$ClientId     = "<your-app-id>"
)

$types   = "Single post","Double post","Four post","Cantilever"
$regions = "Texas","Oklahoma","Louisiana","New Mexico","Arkansas","Tennessee"

function Add-CommonColumns($list) {
  Add-PnPField -List $list -DisplayName "Design ID" -InternalName "DesignID" -Type Text -AddToDefaultView | Out-Null
  Add-PnPField -List $list -DisplayName "Carport type" -InternalName "CarportType" -Type Choice -Choices $types -AddToDefaultView | Out-Null
  Add-PnPField -List $list -DisplayName "Width (ft)" -InternalName "WidthFt" -Type Number -AddToDefaultView | Out-Null
  Add-PnPField -List $list -DisplayName "Length (ft)" -InternalName "LengthFt" -Type Number -AddToDefaultView | Out-Null
  Add-PnPField -List $list -DisplayName "Wind speed (mph)" -InternalName "WindMph" -Type Number -AddToDefaultView | Out-Null
  Add-PnPField -List $list -DisplayName "Ground snow load (psf)" -InternalName "SnowPsf" -Type Number -AddToDefaultView | Out-Null
  Add-PnPField -List $list -DisplayName "Region" -InternalName "Region" -Type Choice -Choices $regions -AddToDefaultView | Out-Null
}

# 1) Internal library: originals and sealed drawings (never shared outside)
Connect-PnPOnline -Url $InternalSite -Interactive -ClientId $ClientId
New-PnPList -Title "Carport Designs" -Template DocumentLibrary -OnQuickLaunch | Out-Null
Add-CommonColumns "Carport Designs"
Add-PnPField -List "Carport Designs" -DisplayName "Client" -InternalName "DesignClient" -Type Text | Out-Null
Add-PnPField -List "Carport Designs" -DisplayName "Job number" -InternalName "JobNumber" -Type Text -AddToDefaultView | Out-Null
Add-PnPField -List "Carport Designs" -DisplayName "Sealed" -InternalName "Sealed" -Type Boolean -AddToDefaultView | Out-Null
Add-PnPField -List "Carport Designs" -DisplayName "Preview published" -InternalName "PreviewPublished" -Type Boolean | Out-Null
Set-PnPSite -Identity $InternalSite -Sharing Disabled          # internal only

# 2) Customer catalog site: previews only, customer-safe columns
Connect-PnPOnline -Url $CatalogSite -Interactive -ClientId $ClientId
New-PnPList -Title "Design Catalog" -Template DocumentLibrary -OnQuickLaunch | Out-Null
Add-CommonColumns "Design Catalog"
Add-PnPView -List "Design Catalog" -Title "By type" -Fields "Name","DesignID","WindMph","SnowPsf","Region" -Query "<GroupBy Collapse='TRUE'><FieldRef Name='CarportType'/></GroupBy>" | Out-Null
Add-PnPView -List "Design Catalog" -Title "High wind (140+ mph)" -Fields "Name","DesignID","CarportType","WidthFt","LengthFt","Region" -Query "<Where><Geq><FieldRef Name='WindMph'/><Value Type='Number'>140</Value></Geq></Where>" | Out-Null
Add-PnPView -List "Design Catalog" -Title "By region" -Fields "Name","DesignID","CarportType","WindMph" -Query "<GroupBy Collapse='TRUE'><FieldRef Name='Region'/></GroupBy>" | Out-Null
# Guests who sign in (or use a one-time code), not anonymous links
Set-PnPSite -Identity $CatalogSite -Sharing ExistingAndNewExternalUsers
# Customers get Read on the site (add them to the Visitors group when you invite them)

# 3) Upload the previews and metadata produced by scripts/canopy.py previews
Import-Csv "$PSScriptRoot/../out/catalog-import.csv" | ForEach-Object {
  $w, $l = ($_.size -replace " ft","") -split " x "
  Add-PnPFile -Path "$PSScriptRoot/../out/previews/$($_.preview_file)" -Folder "Design Catalog" -Values @{
    DesignID = $_.design_id; CarportType = $_.type; WidthFt = [int]$w; LengthFt = [int]$l
    WindMph = [int]$_.wind_mph; SnowPsf = [int]$_.ground_snow_psf; Region = $_.region } -ErrorAction Continue | Out-Null
}
Write-Host "Done. Remember: rows without a preview PDF in out/previews/ are skipped with a warning."
