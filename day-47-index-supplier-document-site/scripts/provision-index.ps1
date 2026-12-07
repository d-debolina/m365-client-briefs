<#
  INDEX – provision site columns, content types, the Suppliers list, the three libraries and the saved views
  from the CSV/JSON files in ..\data. Uses PnP PowerShell (community module, no Microsoft SLA).

  Prerequisites: PnP.PowerShell 3.x, PowerShell 7.4+, your own Entra app registration for PnP
  (Register-PnPEntraIDAppForInteractiveLogin), and Site Owner on the target site.
  Test in a DEV site first. The script is idempotent-ish: it skips things that already exist.
#>
param(
  [Parameter(Mandatory)] [string] $SiteUrl,     # e.g. https://<tenant>.sharepoint.com/sites/supplier-docs
  [Parameter(Mandatory)] [string] $ClientId     # your PnP app registration
)
$ErrorActionPreference = 'Stop'
$data = Join-Path $PSScriptRoot '..\data'
Connect-PnPOnline -Url $SiteUrl -ClientId $ClientId -Interactive

$group = 'Tailspin Supplier Documents'

# 1. Suppliers list (the lookup source)
if (-not (Get-PnPList -Identity 'Suppliers' -ErrorAction SilentlyContinue)) {
  New-PnPList -Title 'Suppliers' -Template GenericList -OnQuickLaunch | Out-Null
  Add-PnPField -List 'Suppliers' -DisplayName 'Supplier ID' -InternalName 'IdxSupplierID' -Type Text -AddToDefaultView | Out-Null
  Add-PnPField -List 'Suppliers' -DisplayName 'Category' -InternalName 'IdxCategory' -Type Choice `
    -Choices 'Resins','Films','Inks','Adhesives','Cores','Labels' -AddToDefaultView | Out-Null
  Add-PnPField -List 'Suppliers' -DisplayName 'Status' -InternalName 'IdxSupplierStatus' -Type Choice -Choices 'Active','Inactive' -AddToDefaultView | Out-Null
  Set-PnPField -List 'Suppliers' -Identity 'Title' -Values @{ Title = 'Supplier name' }
  Import-Csv (Join-Path $data 'suppliers.csv') | ForEach-Object {
    Add-PnPListItem -List 'Suppliers' -Values @{ Title = $_.SupplierName; IdxSupplierID = $_.SupplierID; IdxCategory = $_.Category; IdxSupplierStatus = $_.Status } | Out-Null
  }
}
$suppliersListId = (Get-PnPList -Identity 'Suppliers').Id

# 2. Site columns
$choices = @{
  IdxDocType      = 'Price list','Price notice','Quotation','Contract','Correspondence','TDS','SDS','Certificate','Spec'
  IdxPriceStatus  = 'Current','Superseded','Pending review'
  IdxCurrency     = 'CAD','USD','EUR'
  IdxReviewStatus = 'Pending review','Approved','Rejected'
}
foreach ($c in Import-Csv (Join-Path $data 'site_columns.csv')) {
  if (Get-PnPField -Identity $c.InternalName -ErrorAction SilentlyContinue) { continue }
  $req = if ($c.Required -eq 'Yes') { 'TRUE' } else { 'FALSE' }
  if ($c.Type -like 'Lookup*') {
    $xml = "<Field Type='Lookup' DisplayName='$($c.DisplayName)' Name='$($c.InternalName)' StaticName='$($c.InternalName)' " +
           "ID='{$([guid]::NewGuid())}' Group='$group' Required='$req' Indexed='TRUE' List='{$suppliersListId}' ShowField='Title' />"
    Add-PnPFieldFromXml -FieldXml $xml | Out-Null
  } elseif ($c.Type -eq 'Choice') {
    Add-PnPField -DisplayName $c.DisplayName -InternalName $c.InternalName -Type Choice -Choices $choices[$c.InternalName] -Group $group -Required:($c.Required -eq 'Yes') | Out-Null
  } else {
    $type = @{ Text = 'Text'; Date = 'DateTime' }[$c.Type]
    Add-PnPField -DisplayName $c.DisplayName -InternalName $c.InternalName -Type $type -Group $group -Required:($c.Required -eq 'Yes') | Out-Null
  }
}

# 3. Content types
$ctDef = Get-Content (Join-Path $data 'content_types.json') -Raw | ConvertFrom-Json
foreach ($ct in $ctDef.contentTypes) {
  if (-not (Get-PnPContentType -Identity $ct.name -ErrorAction SilentlyContinue)) {
    Add-PnPContentType -Name $ct.name -Group $group -ParentContentType (Get-PnPContentType -Identity 'Document') | Out-Null
  }
  foreach ($col in $ct.columns) { Add-PnPFieldToContentType -Field $col -ContentType $ct.name -ErrorAction SilentlyContinue }
}

# 4. Libraries, content types, indexes
$libs = @{
  'Supplier Pricing'        = @('Supplier Commercial Document')
  'Technical Data Sheets'   = @('Supplier Technical Document')
  'Supplier Correspondence' = @('Supplier Commercial Document','Supplier Technical Document')
}
foreach ($lib in $libs.Keys) {
  if (-not (Get-PnPList -Identity $lib -ErrorAction SilentlyContinue)) { New-PnPList -Title $lib -Template DocumentLibrary -EnableContentTypes | Out-Null }
  foreach ($ct in $libs[$lib]) { Add-PnPContentTypeToList -List $lib -ContentType $ct -DefaultContentType -ErrorAction SilentlyContinue }
  foreach ($c in (Import-Csv (Join-Path $data 'site_columns.csv') | Where-Object Indexed -eq 'Yes')) {
    Set-PnPField -List $lib -Identity $c.InternalName -Values @{ Indexed = $true } -ErrorAction SilentlyContinue
  }
}

# 5. Views (filters are written as simple CAML here; extend Build-Caml for date filters)
function Build-Caml([string]$flt) {
  if (-not $flt) { return '' }
  $f, $v = $flt -split '=', 2
  if ($f -eq 'ContentType') { return "<Where><Eq><FieldRef Name='ContentType'/><Value Type='Computed'>$v</Value></Eq></Where>" }
  if ($flt -match '<=\+(\d+)') { return "<Where><Leq><FieldRef Name='$($flt.Split('<')[0])'/><Value Type='DateTime'><Today OffsetDays='$($Matches[1])'/></Value></Leq></Where>" }
  if ($flt -match '>=-(\d+)')  { return "<Where><Geq><FieldRef Name='$($flt.Split('>')[0])'/><Value Type='DateTime'><Today OffsetDays='-$($Matches[1])'/></Value></Geq></Where>" }
  return "<Where><Eq><FieldRef Name='$f'/><Value Type='Text'>$v</Value></Eq></Where>"
}
foreach ($v in Import-Csv (Join-Path $data 'views.csv')) {
  if (Get-PnPView -List $v.Library -Identity $v.ViewName -ErrorAction SilentlyContinue) { continue }
  $fields = $v.Columns -replace 'Supplier;', 'IdxSupplier;' -split ';'
  $query = Build-Caml $v.Filter
  if ($v.GroupBy) { $query += "<GroupBy Collapse='TRUE'><FieldRef Name='$($v.GroupBy -replace '^Supplier$','IdxSupplier')'/></GroupBy>" }
  $sortField, $dir = $v.Sort -split ' '
  $query += "<OrderBy><FieldRef Name='$($sortField -replace '^Supplier$','IdxSupplier')' Ascending='$(($dir -eq 'asc').ToString().ToUpper())'/></OrderBy>"
  Add-PnPView -List $v.Library -Title $v.ViewName -Fields $fields -Query $query | Out-Null
}
Write-Host "INDEX provisioned on $SiteUrl. Now set permissions from data\permissions_matrix.csv and run the acceptance tests." -ForegroundColor Green
