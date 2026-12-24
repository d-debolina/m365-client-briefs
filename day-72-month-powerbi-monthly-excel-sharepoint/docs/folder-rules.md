# Folder rules (give this to whoever drops the files)

1. One workbook per month, named exactly `Sales_YYYY-MM.xlsx` (e.g. `Sales_2027-07.xlsx`).
2. Data is in an Excel **table** called `Sales` (Insert → Table, then Table Design → Table Name).
3. Columns: `Date`, `Region`, `Product`, `Units`, `Revenue`. Extra columns are fine, they're ignored.
4. Don't keep copies or drafts in this folder. Use a `Drafts` folder next to it.
5. Avoid `#`, `%` and `$` in file names (they break the SharePoint connector).
6. Drop the file, then wait for the next scheduled refresh (or ask the report owner for **Refresh now**).

The report shows "Data through <month>" and "Files loaded", so you can see straight away whether your month is in.
