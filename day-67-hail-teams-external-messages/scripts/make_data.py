"""Create the fictional sample data for Day 67 HAIL (Contoso Chartering, a made-up shipbroking firm)."""
import csv, json, pathlib
DATA = pathlib.Path(__file__).resolve().parents[1] / "data"
DATA.mkdir(exist_ok=True)

def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

H = ["contact_id", "display_name", "company", "work_email", "source_group", "interest", "last_reply", "open_position"]
write("contacts.csv", H, [
    # group A: work email known
    ["C01", "Mara Lind", "Northwind Shipping", "mara.lind@northwind.example", "email known", "Supramax", "2026-11-03", "Baltic, 10-15 Feb"],
    ["C02", "Tom Okoye", "Northwind Shipping", "Tom.Okoye@Northwind.example", "email known", "Panamax", "2026-10-20", "Black Sea, 1-5 Mar"],
    ["C03", "Ines Duarte", "Fabrikam Bulk", "ines.duarte@fabrikam.example", "email known", "Supramax", "2026-12-01", "ECSA, 20-25 Feb"],
    ["C04", "Jon Berg", "Tailspin Tankers", "jon.berg@tailspin.example", "email known", "Handysize", "2026-09-14", "Continent, 5-9 Feb"],
    ["C05", "Aiko Mori", "Woodgrove Lines", "aiko.mori@woodgrove.example", "email known", "Supramax", "2026-11-28", "SE Asia, 12-18 Feb"],
    ["C06", "Paul Reyes", "Litware Marine", "paul.reyes@litware.example", "email known", "Handysize", "2026-08-02", "US Gulf, 1-7 Mar"],
    ["C07", "Lena Fox", "Adatum Cargo", "lena.fox@adatum.example", "email known", "Panamax", "2026-12-10", "Baltic, 3-8 Mar"],
    ["C08", "Mara Lind", "Northwind Shipping", "MARA.LIND@northwind.example", "email known", "Supramax", "2026-11-03", "Baltic, 10-15 Feb"],  # duplicate
    # group B: email hidden in the old chat tool, some found in the firm's own mail history
    ["C09", "Omar Haddad", "Fabrikam Bulk", "omar.haddad@fabrikam.example", "email hidden", "Panamax", "2026-07-22", "Med, 8-12 Feb"],
    ["C10", "Greta Holm", "Woodgrove Lines", "", "email hidden", "Supramax", "", "Baltic, 1-4 Mar"],
    ["C11", "Raj Patel", "Private", "raj.charters@outlook.example", "email hidden", "Handysize", "2026-10-05", "WC India, 15-20 Feb"],
    ["C12", "Sofia Rossi", "Adatum Cargo", "", "email hidden", "Panamax", "", "Med, 20-24 Feb"],
    # group C: only a display name
    ["C13", "Capt. Nik", "", "", "display name only", "", "", ""],
    ["C14", "chartering desk", "", "", "display name only", "", "", ""],
    ["C15", "Wei Zhang", "Litware Marine", "wei.zhang@litware.example", "display name only", "Handysize", "2026-06-30", "N China, 10-14 Feb"],
    ["C16", "bulk_king77", "", "", "display name only", "", "", ""],
])
# Mock answers so everything runs offline. Real life: findTenantInformationByDomainName and POST /chats.
(DATA / "mock_graph.json").write_text(json.dumps({
    "tenants": {"northwind.example": "tenant-nw", "fabrikam.example": "tenant-fk", "tailspin.example": "tenant-ts",
                "woodgrove.example": "tenant-wg", "litware.example": "tenant-lw"},
    "chat_blocked": {"tailspin.example": "external access is off on their side"},
    "address_not_found": ["wei.zhang@litware.example"]}, indent=2) + "\n")
write("opt_outs.csv", ["work_email", "date", "how"], [["ines.duarte@fabrikam.example", "2026-12-02", "replied STOP"]])
(DATA / "template.txt").write_text(
    "Hi {first_name}, {vessel} ({interest}, open {open_position}) may suit your current programme. "
    "Shall I send the full details? Reply STOP and I won't message you here again.\n")
write("vessels.csv", ["vessel", "size"], [["MV Contoso Dawn", "Supramax"], ["MV Contoso Tide", "Panamax"], ["MV Contoso Pearl", "Handysize"]])
print("sample data written to", DATA)
