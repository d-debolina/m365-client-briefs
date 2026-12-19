"""Generate fictional sample data for Day 64 GUEST (Contoso Engineering's test tenant).

Everything is made up. Run from the day folder:  python scripts/make_data.py
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)


def write_csv(name, rows):
    with open(DATA / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)


# ---- Project 1: guest requests (export of the SharePoint list "Guest Requests")
reqs = [
    # id, requester, guest email, name, sponsor, show in GAL, status
    (101, "ana@contoso-eng.example", "j.okafor@fabrikam.example", "Jide Okafor", "ana@contoso-eng.example", "Yes", "Pending"),
    (102, "ana@contoso-eng.example", " M.Rossi@Fabrikam.example ", "Marta Rossi", "ana@contoso-eng.example", "No", "Pending"),
    (103, "li@contoso-eng.example", "sam@gmail.example", "Sam Lee", "li@contoso-eng.example", "No", "Pending"),
    (104, "li@contoso-eng.example", "p.nair@adatum.example", "Priya Nair", "li@contoso-eng.example", "Yes", "Pending"),
    (105, "omar@contoso-eng.example", "k.berg@northwind.example", "Kai Berg", "omar@contoso-eng.example", "No", "Pending"),
    (106, "omar@contoso-eng.example", "not-an-email", "Test Entry", "omar@contoso-eng.example", "No", "Pending"),
    (107, "ana@contoso-eng.example", "j.okafor@fabrikam.example", "Jide Okafor", "ana@contoso-eng.example", "Yes", "Pending"),
    (108, "li@contoso-eng.example", "t.ng@tailspin.example", "Tara Ng", "li@contoso-eng.example", "No", "Pending"),
    (109, "omar@contoso-eng.example", "r.diaz@litware.example", "Rosa Diaz", "omar@contoso-eng.example", "Yes", "Completed"),
    (110, "ana@contoso-eng.example", "e.chen@woodgrove.example", "Eli Chen", "", "No", "Pending"),
]
write_csv("guest_requests.csv", [
    {"RequestID": r[0], "RequestedBy": r[1], "GuestEmail": r[2], "GuestDisplayName": r[3], "Sponsor": r[4],
     "ShowInGAL": r[5], "Status": r[6], "ProcessingKey": "", "Message": ""} for r in reqs])

# ---- domain rules (SharePoint list "Domain Rules")
write_csv("domain_rules.csv", [
    {"Domain": "fabrikam.example", "Rule": "Approved", "Notes": "Joint venture partner"},
    {"Domain": "adatum.example", "Rule": "Approved", "Notes": "Auditor"},
    {"Domain": "tailspin.example", "Rule": "Approved", "Notes": "New supplier, added this month"},
    {"Domain": "litware.example", "Rule": "Approved", "Notes": "Consultants"},
    {"Domain": "woodgrove.example", "Rule": "Approved", "Notes": "Bank"},
    {"Domain": "gmail.example", "Rule": "Restricted", "Notes": "Consumer mail – never"},
    {"Domain": "northwind.example", "Rule": "Restricted", "Notes": "Competitor"},
])

# ---- current Entra collaboration allow list (what External collaboration settings holds today)
(DATA / "entra_allow_list.json").write_text(json.dumps(
    {"mode": "allow", "domains": ["fabrikam.example", "adatum.example", "litware.example", "woodgrove.example"]}, indent=2))

# ---- users that already exist in the directory
(DATA / "existing_users.json").write_text(json.dumps([
    {"id": "u-01", "userType": "Guest", "mail": "p.nair@adatum.example", "otherMails": ["p.nair@adatum.example"],
     "userPrincipalName": "p.nair_adatum.example#EXT#@contosoeng.onmicrosoft.example", "showInAddressList": False},
    {"id": "u-02", "userType": "Member", "mail": "ana@contoso-eng.example", "otherMails": [],
     "userPrincipalName": "ana@contoso-eng.example", "showInAddressList": True},
], indent=2))

# ---- Project 2: groups delta (Graph /groups/delta page, trimmed)
(DATA / "groups_delta.json").write_text(json.dumps({
    "value": [
        {"id": "g-01", "displayName": "Bridge Project – Fabrikam JV", "mailNickname": "bridgejv", "resourceProvisioningOptions": ["Team"]},
        {"id": "g-02", "displayName": "Finance Close", "mailNickname": "fincl", "resourceProvisioningOptions": ["Team"]},
        {"id": "g-03", "displayName": "All Staff Distribution", "mailNickname": "allstaff", "resourceProvisioningOptions": []},
        {"id": "g-04", "displayName": "Supplier Onboarding", "mailNickname": "supponb", "resourceProvisioningOptions": ["Team"]},
        {"id": "g-05", "displayName": "Legal Matter 7", "mailNickname": "legal7", "resourceProvisioningOptions": ["Team"]},
        {"id": "g-06", "displayName": "Old Pilot Team", "@removed": {"reason": "deleted"}},
        {"id": "g-07", "displayName": "Audit Room 2026", "mailNickname": "audit26", "resourceProvisioningOptions": ["Team"]},
    ],
    "@odata.deltaLink": "https://graph.microsoft.com/v1.0/groups/delta?$deltatoken=SAMPLE-TOKEN-2"}, indent=2))

# ---- state of each group's site and group (what Get-SPOSite / Get-UnifiedGroup would return)
(DATA / "site_state.json").write_text(json.dumps({
    "tenant": {"SharingCapability": "ExternalUserSharingOnly", "AppBypassInformationBarriers": True},
    "sites": {
        "g-01": {"url": "https://contosoeng.sharepoint.example/sites/bridgejv", "InformationBarriersMode": "Implicit",
                 "GroupIBMode": "Implicit", "SharingCapability": "Disabled", "ShowPeoplePickerSuggestionsForGuestUsers": False},
        "g-02": {"url": "https://contosoeng.sharepoint.example/sites/fincl", "InformationBarriersMode": "Implicit",
                 "GroupIBMode": "Implicit", "SharingCapability": "Disabled", "ShowPeoplePickerSuggestionsForGuestUsers": False},
        "g-04": {"url": "https://contosoeng.sharepoint.example/sites/supponb", "InformationBarriersMode": "Open",
                 "GroupIBMode": "Open", "SharingCapability": "ExternalUserSharingOnly", "ShowPeoplePickerSuggestionsForGuestUsers": True},
        "g-05": {"url": "https://contosoeng.sharepoint.example/sites/legal7", "InformationBarriersMode": "Explicit",
                 "GroupIBMode": "Explicit", "SharingCapability": "Disabled", "ShowPeoplePickerSuggestionsForGuestUsers": False},
        "g-07": {"url": "https://contosoeng.sharepoint.example/sites/audit26", "InformationBarriersMode": "Implicit",
                 "GroupIBMode": "Implicit", "SharingCapability": "Disabled", "ShowPeoplePickerSuggestionsForGuestUsers": False},
    }}, indent=2))

# ---- which sites security has authorised for guest collaboration (SharePoint list "Site Authorisations")
write_csv("site_authorisations.csv", [
    {"MailNickname": "bridgejv", "Authorised": "Yes", "TargetSharing": "ExternalUserSharingOnly", "ApprovedBy": "secops@contoso-eng.example"},
    {"MailNickname": "supponb", "Authorised": "Yes", "TargetSharing": "ExternalUserSharingOnly", "ApprovedBy": "secops@contoso-eng.example"},
    {"MailNickname": "legal7", "Authorised": "Yes", "TargetSharing": "ExternalUserSharingOnly", "ApprovedBy": "secops@contoso-eng.example"},
    {"MailNickname": "audit26", "Authorised": "Yes", "TargetSharing": "ExternalUserAndGuestSharing", "ApprovedBy": "secops@contoso-eng.example"},
])
print("data written")
