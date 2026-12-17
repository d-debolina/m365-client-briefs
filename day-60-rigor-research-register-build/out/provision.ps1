# RIGOR provisioning sample – generated from the approved workbook by rigor.py. UNTESTED: run in a DEV site first.
# Needs PnP.PowerShell and your own Entra app registration (Connect-PnPOnline -ClientId). No secrets in this file.
param([Parameter(Mandatory)][string]$SiteUrl, [Parameter(Mandatory)][string]$ClientId)
Connect-PnPOnline -Url $SiteUrl -ClientId $ClientId -Interactive

New-PnPList -Title 'Research Register' -Url 'Lists/ResearchRegister' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Amendments' -Url 'Lists/Amendments' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Data Management Plans' -Url 'Lists/DataPlans' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Ethics Reviews' -Url 'Lists/EthicsReviews' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Funding Sources' -Url 'Lists/FundingSources' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Investigators' -Url 'Lists/Investigators' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Milestones' -Url 'Lists/Milestones' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Research Outputs' -Url 'Lists/Outputs' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Research Partners' -Url 'Lists/Partners' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue
New-PnPList -Title 'Risks and Issues' -Url 'Lists/RisksIssues' -Template GenericList -OnQuickLaunch -ErrorAction SilentlyContinue

Add-PnPField -List 'Research Register' -DisplayName 'Reference number' -InternalName 'RefNo' -Type Text -Required -AddToDefaultView:$true
Set-PnPField -List 'Research Register' -Identity 'RefNo' -Values @{Indexed=$true}
Set-PnPField -List 'Research Register' -Identity Title -Values @{Title='Project title'}
Add-PnPField -List 'Research Register' -DisplayName 'Short title' -InternalName 'ShortTitle' -Type Text -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Status' -InternalName 'Status' -Type Choice -Required -AddToDefaultView:$true
Set-PnPField -List 'Research Register' -Identity 'Status' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Stage' -InternalName 'Stage' -Type Choice -Required -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'Stage' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Department' -InternalName 'Department' -Type Choice -Required -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'Department' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Research theme' -InternalName 'Theme' -Type Choice -Required -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Study type' -InternalName 'StudyType' -Type Choice -Required -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Confidentiality' -InternalName 'Confidentiality' -Type Choice -Required -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'Confidentiality' -Values @{Indexed=$true}
$lk = (Get-PnPList -Identity 'Lists/Investigators').Id
Add-PnPFieldFromXml -List 'Research Register' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Principal investigator' Name='PI' StaticName='PI' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Research Register' -Identity 'PI' -Values @{Indexed=$true}
$lk = (Get-PnPList -Identity 'Lists/Investigators').Id
Add-PnPFieldFromXml -List 'Research Register' -FieldXml "<Field Type='LookupMulti' Mult='TRUE' DisplayName='Co-investigators' Name='CoInvestigators' StaticName='CoInvestigators' List='{$lk}' ShowField='Title' Required='FALSE' />"
Add-PnPField -List 'Research Register' -DisplayName 'Research officer' -InternalName 'ResearchOfficer' -Type User -Required -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'ResearchOfficer' -Values @{Indexed=$true}
$lk = (Get-PnPList -Identity 'Lists/FundingSources').Id
Add-PnPFieldFromXml -List 'Research Register' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Funder' Name='Funder' StaticName='Funder' List='{$lk}' ShowField='Title' Required='FALSE' />"
$lk = (Get-PnPList -Identity 'Lists/EthicsReviews').Id
Add-PnPFieldFromXml -List 'Research Register' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Ethics review' Name='EthicsRef' StaticName='EthicsRef' List='{$lk}' ShowField='Title' Required='FALSE' />"
$lk = (Get-PnPList -Identity 'Lists/Partners').Id
Add-PnPFieldFromXml -List 'Research Register' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Lead partner' Name='LeadPartner' StaticName='LeadPartner' List='{$lk}' ShowField='Title' Required='FALSE' />"
$lk = (Get-PnPList -Identity 'Lists/DataPlans').Id
Add-PnPFieldFromXml -List 'Research Register' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Data management plan' Name='DataPlan' StaticName='DataPlan' List='{$lk}' ShowField='Title' Required='FALSE' />"
Add-PnPField -List 'Research Register' -DisplayName 'Submitted on' -InternalName 'SubmittedOn' -Type DateTime -Required -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'SubmittedOn' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Approved on' -InternalName 'ApprovedOn' -Type DateTime -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Start date' -InternalName 'StartDate' -Type DateTime -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'StartDate' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Planned end date' -InternalName 'EndDate' -Type DateTime -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'EndDate' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Actual end date' -InternalName 'ActualEnd' -Type DateTime -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Ethics expiry' -InternalName 'EthicsExpiry' -Type DateTime -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'EthicsExpiry' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Next review date' -InternalName 'NextReview' -Type DateTime -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'NextReview' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Total budget' -InternalName 'BudgetTotal' -Type Currency -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Budget spent' -InternalName 'BudgetSpent' -Type Currency -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Target participants' -InternalName 'ParticipantsTarget' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Enrolled participants' -InternalName 'ParticipantsEnrolled' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Priority' -InternalName 'Priority' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Overall risk' -InternalName 'RiskRating' -Type Choice -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'RiskRating' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Lay summary' -InternalName 'Summary' -Type Note -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Objectives' -InternalName 'Objectives' -Type Note -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Methods summary' -InternalName 'Methods' -Type Note -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Keywords' -InternalName 'Keywords' -Type Text -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Approval outcome' -InternalName 'ApprovalOutcome' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Approval comments' -InternalName 'ApprovalComments' -Type Note -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Approved by' -InternalName 'ApprovedBy' -Type User -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Last reminder sent' -InternalName 'LastReminder' -Type DateTime -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reminder count' -InternalName 'ReminderCount' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Document folder' -InternalName 'DocFolderUrl' -Type URL -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Closure reason' -InternalName 'ClosureReason' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Closure notes' -InternalName 'ClosureNotes' -Type Note -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Archived on' -InternalName 'ArchivedOn' -Type DateTime -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 1' -InternalName 'PortfolioFlag01' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 2' -InternalName 'PortfolioFlag02' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 3' -InternalName 'PortfolioFlag03' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 4' -InternalName 'PortfolioFlag04' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 5' -InternalName 'PortfolioFlag05' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 6' -InternalName 'PortfolioFlag06' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 7' -InternalName 'PortfolioFlag07' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 8' -InternalName 'PortfolioFlag08' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 9' -InternalName 'PortfolioFlag09' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio tag 10' -InternalName 'PortfolioFlag10' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 1' -InternalName 'Kpi01' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 2' -InternalName 'Kpi02' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 3' -InternalName 'Kpi03' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 4' -InternalName 'Kpi04' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 5' -InternalName 'Kpi05' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 6' -InternalName 'Kpi06' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 7' -InternalName 'Kpi07' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 8' -InternalName 'Kpi08' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 9' -InternalName 'Kpi09' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 10' -InternalName 'Kpi10' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 11' -InternalName 'Kpi11' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Reporting measure 12' -InternalName 'Kpi12' -Type Number -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Sponsor' -InternalName 'Sponsor' -Type Text -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Region' -InternalName 'Region' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Population studied' -InternalName 'Population' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Setting' -InternalName 'Setting' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Phase' -InternalName 'Phase' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Publicly registered' -InternalName 'Registered' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Registry ID' -InternalName 'RegistryId' -Type Text -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Open access planned' -InternalName 'OpenAccess' -Type Boolean -AddToDefaultView:$false
Add-PnPField -List 'Research Register' -DisplayName 'Portfolio year' -InternalName 'PortfolioYear' -Type Number -AddToDefaultView:$false
Set-PnPField -List 'Research Register' -Identity 'PortfolioYear' -Values @{Indexed=$true}
Add-PnPField -List 'Research Register' -DisplayName 'Internal notes' -InternalName 'Notes' -Type Note -AddToDefaultView:$false
Set-PnPField -List 'Amendments' -Identity Title -Values @{Title='Amendment'}
$lk = (Get-PnPList -Identity 'Lists/ResearchRegister').Id
Add-PnPFieldFromXml -List 'Amendments' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Project' Name='Project' StaticName='Project' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Amendments' -Identity 'Project' -Values @{Indexed=$true}
Add-PnPField -List 'Amendments' -DisplayName 'Type' -InternalName 'AmendmentType' -Type Choice -Required -AddToDefaultView:$false
Add-PnPField -List 'Amendments' -DisplayName 'Decision' -InternalName 'Decision' -Type Choice -AddToDefaultView:$false
Set-PnPField -List 'Amendments' -Identity 'Decision' -Values @{Indexed=$true}
Add-PnPField -List 'Amendments' -DisplayName 'Decided on' -InternalName 'DecidedOn' -Type DateTime -AddToDefaultView:$false
Set-PnPField -List 'Data Management Plans' -Identity Title -Values @{Title='Plan name'}
$lk = (Get-PnPList -Identity 'Lists/ResearchRegister').Id
Add-PnPFieldFromXml -List 'Data Management Plans' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Project' Name='Project' StaticName='Project' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Data Management Plans' -Identity 'Project' -Values @{Indexed=$true}
Add-PnPField -List 'Data Management Plans' -DisplayName 'Storage location' -InternalName 'StorageLocation' -Type Choice -Required -AddToDefaultView:$false
Add-PnPField -List 'Data Management Plans' -DisplayName 'Contains personal data' -InternalName 'ContainsPersonalData' -Type Boolean -Required -AddToDefaultView:$false
Set-PnPField -List 'Data Management Plans' -Identity 'ContainsPersonalData' -Values @{Indexed=$true}
Add-PnPField -List 'Data Management Plans' -DisplayName 'Retention (years)' -InternalName 'RetentionYears' -Type Number -AddToDefaultView:$false
Set-PnPField -List 'Ethics Reviews' -Identity Title -Values @{Title='Ethics reference'}
Add-PnPField -List 'Ethics Reviews' -DisplayName 'Committee' -InternalName 'Committee' -Type Choice -Required -AddToDefaultView:$false
Add-PnPField -List 'Ethics Reviews' -DisplayName 'Decision' -InternalName 'Decision' -Type Choice -AddToDefaultView:$false
Set-PnPField -List 'Ethics Reviews' -Identity 'Decision' -Values @{Indexed=$true}
Add-PnPField -List 'Ethics Reviews' -DisplayName 'Expires on' -InternalName 'ExpiresOn' -Type DateTime -AddToDefaultView:$false
Set-PnPField -List 'Ethics Reviews' -Identity 'ExpiresOn' -Values @{Indexed=$true}
$lk = (Get-PnPList -Identity 'Lists/ResearchRegister').Id
Add-PnPFieldFromXml -List 'Ethics Reviews' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Project' Name='Project' StaticName='Project' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Ethics Reviews' -Identity 'Project' -Values @{Indexed=$true}
Set-PnPField -List 'Funding Sources' -Identity Title -Values @{Title='Funder'}
Add-PnPField -List 'Funding Sources' -DisplayName 'Award number' -InternalName 'AwardNo' -Type Text -AddToDefaultView:$false
Add-PnPField -List 'Funding Sources' -DisplayName 'Amount' -InternalName 'Amount' -Type Currency -AddToDefaultView:$false
$lk = (Get-PnPList -Identity 'Lists/ResearchRegister').Id
Add-PnPFieldFromXml -List 'Funding Sources' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Project' Name='Project' StaticName='Project' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Funding Sources' -Identity 'Project' -Values @{Indexed=$true}
Set-PnPField -List 'Investigators' -Identity Title -Values @{Title='Name'}
Add-PnPField -List 'Investigators' -DisplayName 'Person' -InternalName 'Person' -Type User -Required -AddToDefaultView:$false
Set-PnPField -List 'Investigators' -Identity 'Person' -Values @{Indexed=$true}
Add-PnPField -List 'Investigators' -DisplayName 'Role' -InternalName 'Role' -Type Choice -Required -AddToDefaultView:$false
Add-PnPField -List 'Investigators' -DisplayName 'Department' -InternalName 'Department' -Type Choice -Required -AddToDefaultView:$false
Set-PnPField -List 'Investigators' -Identity 'Department' -Values @{Indexed=$true}
Set-PnPField -List 'Milestones' -Identity Title -Values @{Title='Milestone'}
$lk = (Get-PnPList -Identity 'Lists/ResearchRegister').Id
Add-PnPFieldFromXml -List 'Milestones' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Project' Name='Project' StaticName='Project' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Milestones' -Identity 'Project' -Values @{Indexed=$true}
Add-PnPField -List 'Milestones' -DisplayName 'Due date' -InternalName 'DueDate' -Type DateTime -Required -AddToDefaultView:$false
Set-PnPField -List 'Milestones' -Identity 'DueDate' -Values @{Indexed=$true}
Add-PnPField -List 'Milestones' -DisplayName 'Done' -InternalName 'Done' -Type Boolean -AddToDefaultView:$false
Set-PnPField -List 'Milestones' -Identity 'Done' -Values @{Indexed=$true}
Add-PnPField -List 'Milestones' -DisplayName 'Owner' -InternalName 'Owner' -Type User -Required -AddToDefaultView:$false
Set-PnPField -List 'Milestones' -Identity 'Owner' -Values @{Indexed=$true}
Set-PnPField -List 'Research Outputs' -Identity Title -Values @{Title='Output title'}
$lk = (Get-PnPList -Identity 'Lists/ResearchRegister').Id
Add-PnPFieldFromXml -List 'Research Outputs' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Project' Name='Project' StaticName='Project' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Research Outputs' -Identity 'Project' -Values @{Indexed=$true}
Add-PnPField -List 'Research Outputs' -DisplayName 'Type' -InternalName 'OutputType' -Type Choice -Required -AddToDefaultView:$false
Set-PnPField -List 'Research Outputs' -Identity 'OutputType' -Values @{Indexed=$true}
Add-PnPField -List 'Research Outputs' -DisplayName 'Published on' -InternalName 'PublishedOn' -Type DateTime -AddToDefaultView:$false
Set-PnPField -List 'Research Outputs' -Identity 'PublishedOn' -Values @{Indexed=$true}
Add-PnPField -List 'Research Outputs' -DisplayName 'DOI or link' -InternalName 'Doi' -Type URL -AddToDefaultView:$false
Set-PnPField -List 'Research Partners' -Identity Title -Values @{Title='Partner'}
Add-PnPField -List 'Research Partners' -DisplayName 'Type' -InternalName 'PartnerType' -Type Choice -AddToDefaultView:$false
Add-PnPField -List 'Research Partners' -DisplayName 'Agreement signed' -InternalName 'AgreementSigned' -Type Boolean -AddToDefaultView:$false
Set-PnPField -List 'Risks and Issues' -Identity Title -Values @{Title='Risk or issue'}
$lk = (Get-PnPList -Identity 'Lists/ResearchRegister').Id
Add-PnPFieldFromXml -List 'Risks and Issues' -FieldXml "<Field Type='Lookup' Mult='FALSE' DisplayName='Project' Name='Project' StaticName='Project' List='{$lk}' ShowField='Title' Required='TRUE' />"
Set-PnPField -List 'Risks and Issues' -Identity 'Project' -Values @{Indexed=$true}
Add-PnPField -List 'Risks and Issues' -DisplayName 'Kind' -InternalName 'Kind' -Type Choice -Required -AddToDefaultView:$false
Add-PnPField -List 'Risks and Issues' -DisplayName 'Rating' -InternalName 'Rating' -Type Choice -Required -AddToDefaultView:$false
Set-PnPField -List 'Risks and Issues' -Identity 'Rating' -Values @{Indexed=$true}
Add-PnPField -List 'Risks and Issues' -DisplayName 'Owner' -InternalName 'Owner' -Type User -Required -AddToDefaultView:$false
Set-PnPField -List 'Risks and Issues' -Identity 'Owner' -Values @{Indexed=$true}

Add-PnPView -List 'Research Register' -Title 'Status - Draft' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=Draft
Add-PnPView -List 'Research Register' -Title 'Status - Submitted' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=Submitted
Add-PnPView -List 'Research Register' -Title 'Status - Under review' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=Under review
Add-PnPView -List 'Research Register' -Title 'Status - Approved' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=Approved
Add-PnPView -List 'Research Register' -Title 'Status - Active' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=Active
Add-PnPView -List 'Research Register' -Title 'Status - On hold' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=On hold
Add-PnPView -List 'Research Register' -Title 'Status - Closing' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=Closing
Add-PnPView -List 'Research Register' -Title 'Status - Closed' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','SubmittedOn' -RowLimit 30  # filter: Status=Closed
Add-PnPView -List 'Research Register' -Title 'Department - Cardiology' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','StartDate','EndDate' -RowLimit 30  # filter: Department=Cardiology
Add-PnPView -List 'Research Register' -Title 'Department - Oncology' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','StartDate','EndDate' -RowLimit 30  # filter: Department=Oncology
Add-PnPView -List 'Research Register' -Title 'Department - Public Health' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','StartDate','EndDate' -RowLimit 30  # filter: Department=Public Health
Add-PnPView -List 'Research Register' -Title 'Department - Paediatrics' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','StartDate','EndDate' -RowLimit 30  # filter: Department=Paediatrics
Add-PnPView -List 'Research Register' -Title 'Department - Mental Health' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','StartDate','EndDate' -RowLimit 30  # filter: Department=Mental Health
Add-PnPView -List 'Research Register' -Title 'Department - Nursing' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','StartDate','EndDate' -RowLimit 30  # filter: Department=Nursing
Add-PnPView -List 'Research Register' -Title 'My projects (PI)' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department' -RowLimit 30  # filter: PI=[Me]
Add-PnPView -List 'Research Register' -Title 'My projects (officer)' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department' -RowLimit 30  # filter: ResearchOfficer=[Me]
Add-PnPView -List 'Research Register' -Title 'Ethics expiring 60 days' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','EthicsRef','EthicsExpiry' -RowLimit 30  # filter: EthicsExpiry<=[Today]+60
Add-PnPView -List 'Research Register' -Title 'Reviews due' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','NextReview' -RowLimit 30  # filter: NextReview<=[Today]+30
Add-PnPView -List 'Research Register' -Title 'High risk' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','RiskRating' -RowLimit 30  # filter: RiskRating=High
Add-PnPView -List 'Research Register' -Title 'Confidential' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','Confidentiality' -RowLimit 30  # filter: Confidentiality=Confidential
Add-PnPView -List 'Research Register' -Title 'Funded' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','Funder','BudgetTotal','BudgetSpent' -RowLimit 30  # filter: Funder<>''
Add-PnPView -List 'Research Register' -Title 'By portfolio year' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','PortfolioYear' -RowLimit 30  # filter: PortfolioYear=[Current]
Add-PnPView -List 'Research Register' -Title 'Partnered' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','LeadPartner' -RowLimit 30  # filter: LeadPartner<>''
Add-PnPView -List 'Research Register' -Title 'Ending in 90 days' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','EndDate' -RowLimit 30  # filter: EndDate<=[Today]+90
Add-PnPView -List 'Research Register' -Title 'Awaiting approval' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','ApprovalOutcome' -RowLimit 30  # filter: ApprovalOutcome=Pending
Add-PnPView -List 'Research Register' -Title 'Portfolio - everything' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','CoInvestigators','Funder','EthicsRef','LeadPartner','DataPlan','ApprovedBy','Created','Modified','Author','Editor' -RowLimit 100  # filter: none
Add-PnPView -List 'Research Register' -Title 'Search by keyword' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','Keywords' -RowLimit 30  # filter: Keywords contains [Input]
Add-PnPView -List 'Research Register' -Title 'All projects' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department' -RowLimit 30  # filter: none
Add-PnPView -List 'Research Register' -Title 'Closed this year' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','ActualEnd','ClosureReason' -RowLimit 30  # filter: Status=Closed;ActualEnd>=[YearStart]
Add-PnPView -List 'Research Register' -Title 'Archived' -Fields 'RefNo','Title','Status','Stage','PI','ResearchOfficer','Department','ArchivedOn' -RowLimit 30  # filter: ArchivedOn<>''
Add-PnPView -List 'Investigators' -Title 'All' -Fields 'Title','Person','Role','Department' -RowLimit 30  # filter: none
Add-PnPView -List 'Investigators' -Title 'By department' -Fields 'Title','Person','Role','Department' -RowLimit 30  # filter: none
Add-PnPView -List 'Investigators' -Title 'Principal investigators' -Fields 'Title','Person','Role','Department' -RowLimit 30  # filter: Role=Principal
Add-PnPView -List 'Investigators' -Title 'Co-investigators' -Fields 'Title','Person','Role','Department' -RowLimit 30  # filter: Role=Co-investigator
Add-PnPView -List 'Investigators' -Title 'Active' -Fields 'Title','Person','Role','Department' -RowLimit 30  # filter: none
Add-PnPView -List 'Investigators' -Title 'Leadership' -Fields 'Title','Person','Role','Department' -RowLimit 30  # filter: none
Add-PnPView -List 'Funding Sources' -Title 'All' -Fields 'Title','AwardNo','Amount','Project' -RowLimit 30  # filter: none
Add-PnPView -List 'Funding Sources' -Title 'By project' -Fields 'Title','AwardNo','Amount','Project' -RowLimit 30  # filter: none
Add-PnPView -List 'Funding Sources' -Title 'Large awards' -Fields 'Title','AwardNo','Amount','Project' -RowLimit 30  # filter: Amount>=100000
Add-PnPView -List 'Funding Sources' -Title 'No award number' -Fields 'Title','AwardNo','Amount','Project' -RowLimit 30  # filter: AwardNo=''
Add-PnPView -List 'Funding Sources' -Title 'Recent' -Fields 'Title','AwardNo','Amount','Project' -RowLimit 30  # filter: none
Add-PnPView -List 'Funding Sources' -Title 'Finance view' -Fields 'Title','AwardNo','Amount','Project' -RowLimit 30  # filter: none
Add-PnPView -List 'Ethics Reviews' -Title 'All' -Fields 'Title','Committee','Decision','ExpiresOn','Project' -RowLimit 30  # filter: none
Add-PnPView -List 'Ethics Reviews' -Title 'Pending' -Fields 'Title','Committee','Decision','ExpiresOn','Project' -RowLimit 30  # filter: Decision=Pending
Add-PnPView -List 'Ethics Reviews' -Title 'Approved' -Fields 'Title','Committee','Decision','ExpiresOn','Project' -RowLimit 30  # filter: Decision=Approved
Add-PnPView -List 'Ethics Reviews' -Title 'Expiring 60 days' -Fields 'Title','Committee','Decision','ExpiresOn','Project' -RowLimit 30  # filter: ExpiresOn<=[Today]+60
Add-PnPView -List 'Ethics Reviews' -Title 'By committee' -Fields 'Title','Committee','Decision','ExpiresOn','Project' -RowLimit 30  # filter: none
Add-PnPView -List 'Ethics Reviews' -Title 'Expired' -Fields 'Title','Committee','Decision','ExpiresOn','Project' -RowLimit 30  # filter: ExpiresOn<[Today]
Add-PnPView -List 'Research Partners' -Title 'All' -Fields 'Title','PartnerType','AgreementSigned' -RowLimit 30  # filter: none
Add-PnPView -List 'Research Partners' -Title 'Universities' -Fields 'Title','PartnerType','AgreementSigned' -RowLimit 30  # filter: PartnerType=University
Add-PnPView -List 'Research Partners' -Title 'Industry' -Fields 'Title','PartnerType','AgreementSigned' -RowLimit 30  # filter: PartnerType=Industry
Add-PnPView -List 'Research Partners' -Title 'Agreement missing' -Fields 'Title','PartnerType','AgreementSigned' -RowLimit 30  # filter: AgreementSigned=No
Add-PnPView -List 'Research Partners' -Title 'By type' -Fields 'Title','PartnerType','AgreementSigned' -RowLimit 30  # filter: none
Add-PnPView -List 'Research Partners' -Title 'Recent' -Fields 'Title','PartnerType','AgreementSigned' -RowLimit 30  # filter: none
Add-PnPView -List 'Milestones' -Title 'All' -Fields 'Title','Project','DueDate','Done','Owner' -RowLimit 30  # filter: none
Add-PnPView -List 'Milestones' -Title 'Due 30 days' -Fields 'Title','Project','DueDate','Done','Owner' -RowLimit 30  # filter: DueDate<=[Today]+30;Done=No
Add-PnPView -List 'Milestones' -Title 'Overdue' -Fields 'Title','Project','DueDate','Done','Owner' -RowLimit 30  # filter: DueDate<[Today];Done=No
Add-PnPView -List 'Milestones' -Title 'My milestones' -Fields 'Title','Project','DueDate','Done','Owner' -RowLimit 30  # filter: Owner=[Me]
Add-PnPView -List 'Milestones' -Title 'Done' -Fields 'Title','Project','DueDate','Done','Owner' -RowLimit 30  # filter: Done=Yes
Add-PnPView -List 'Milestones' -Title 'By project' -Fields 'Title','Project','DueDate','Done','Owner' -RowLimit 30  # filter: none
Add-PnPView -List 'Research Outputs' -Title 'All' -Fields 'Title','Project','OutputType','PublishedOn','Doi' -RowLimit 30  # filter: none
Add-PnPView -List 'Research Outputs' -Title 'Papers' -Fields 'Title','Project','OutputType','PublishedOn','Doi' -RowLimit 30  # filter: OutputType=Paper
Add-PnPView -List 'Research Outputs' -Title 'Datasets' -Fields 'Title','Project','OutputType','PublishedOn','Doi' -RowLimit 30  # filter: OutputType=Dataset
Add-PnPView -List 'Research Outputs' -Title 'This year' -Fields 'Title','Project','OutputType','PublishedOn','Doi' -RowLimit 30  # filter: PublishedOn>=[YearStart]
Add-PnPView -List 'Research Outputs' -Title 'By project' -Fields 'Title','Project','OutputType','PublishedOn','Doi' -RowLimit 30  # filter: none
Add-PnPView -List 'Research Outputs' -Title 'Missing link' -Fields 'Title','Project','OutputType','PublishedOn','Doi' -RowLimit 30  # filter: Doi=''
Add-PnPView -List 'Risks and Issues' -Title 'All' -Fields 'Title','Project','Kind','Rating','Owner' -RowLimit 30  # filter: none
Add-PnPView -List 'Risks and Issues' -Title 'High' -Fields 'Title','Project','Kind','Rating','Owner' -RowLimit 30  # filter: Rating=High
Add-PnPView -List 'Risks and Issues' -Title 'My items' -Fields 'Title','Project','Kind','Rating','Owner' -RowLimit 30  # filter: Owner=[Me]
Add-PnPView -List 'Risks and Issues' -Title 'Risks' -Fields 'Title','Project','Kind','Rating','Owner' -RowLimit 30  # filter: Kind=Risk
Add-PnPView -List 'Risks and Issues' -Title 'Issues' -Fields 'Title','Project','Kind','Rating','Owner' -RowLimit 30  # filter: Kind=Issue
Add-PnPView -List 'Risks and Issues' -Title 'By project' -Fields 'Title','Project','Kind','Rating','Owner' -RowLimit 30  # filter: none
Add-PnPView -List 'Data Management Plans' -Title 'All' -Fields 'Title','Project','StorageLocation','ContainsPersonalData','RetentionYears' -RowLimit 30  # filter: none
Add-PnPView -List 'Data Management Plans' -Title 'Personal data' -Fields 'Title','Project','StorageLocation','ContainsPersonalData','RetentionYears' -RowLimit 30  # filter: ContainsPersonalData=Yes
Add-PnPView -List 'Data Management Plans' -Title 'By storage' -Fields 'Title','Project','StorageLocation','ContainsPersonalData','RetentionYears' -RowLimit 30  # filter: none
Add-PnPView -List 'Data Management Plans' -Title 'By project' -Fields 'Title','Project','StorageLocation','ContainsPersonalData','RetentionYears' -RowLimit 30  # filter: none
Add-PnPView -List 'Data Management Plans' -Title 'Retention 10y+' -Fields 'Title','Project','StorageLocation','ContainsPersonalData','RetentionYears' -RowLimit 30  # filter: RetentionYears>=10
Add-PnPView -List 'Data Management Plans' -Title 'Recent' -Fields 'Title','Project','StorageLocation','ContainsPersonalData','RetentionYears' -RowLimit 30  # filter: none
Add-PnPView -List 'Amendments' -Title 'All' -Fields 'Title','Project','AmendmentType','Decision','DecidedOn' -RowLimit 30  # filter: none
Add-PnPView -List 'Amendments' -Title 'Pending' -Fields 'Title','Project','AmendmentType','Decision','DecidedOn' -RowLimit 30  # filter: Decision=Pending
Add-PnPView -List 'Amendments' -Title 'Approved' -Fields 'Title','Project','AmendmentType','Decision','DecidedOn' -RowLimit 30  # filter: Decision=Approved
Add-PnPView -List 'Amendments' -Title 'By type' -Fields 'Title','Project','AmendmentType','Decision','DecidedOn' -RowLimit 30  # filter: none
Add-PnPView -List 'Amendments' -Title 'By project' -Fields 'Title','Project','AmendmentType','Decision','DecidedOn' -RowLimit 30  # filter: none
Add-PnPView -List 'Amendments' -Title 'This year' -Fields 'Title','Project','AmendmentType','Decision','DecidedOn' -RowLimit 30  # filter: DecidedOn>=[YearStart]

Add-PnPFolder -Name '01 Proposal' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '02 Ethics' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '03 Contracts' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '04 Funding' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '05 Protocols' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '06 Data Management' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '07 Progress Reports' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '08 Outputs' -Folder 'Research Documents' -ErrorAction SilentlyContinue
Add-PnPFolder -Name '09 Closure' -Folder 'Research Documents' -ErrorAction SilentlyContinue

New-PnPGroup -Title 'RIGOR Owners' -ErrorAction SilentlyContinue  # add Entra group sg-rigor-admins as the only member
New-PnPGroup -Title 'RIGOR Officers' -ErrorAction SilentlyContinue  # add Entra group sg-rigor-officers as the only member
New-PnPGroup -Title 'RIGOR Investigators' -ErrorAction SilentlyContinue  # add Entra group sg-rigor-investigators as the only member
New-PnPGroup -Title 'RIGOR Readers' -ErrorAction SilentlyContinue  # add Entra group sg-rigor-leadership as the only member
New-PnPGroup -Title 'RIGOR Build (time-limited)' -ErrorAction SilentlyContinue  # add Entra group sg-rigor-build-temp as the only member
Write-Host 'Done. Now run rigor.py validate against the live site export and compare.'
