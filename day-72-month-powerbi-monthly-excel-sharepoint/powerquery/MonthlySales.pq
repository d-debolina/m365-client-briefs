// MONTH · Power Query (M) for Power BI Desktop
// One query that combines every Sales_YYYY-MM.xlsx in a SharePoint folder, survives renamed/extra columns,
// and takes the Month from the file name (not from someone typing it in a cell).
// Replace the two parameters with yours. Everything else stays as is.

let
    SiteUrl    = "https://contoso.sharepoint.com/sites/Finance",   // the SITE url, not the folder url
    FolderPath = "Shared Documents/Monthly Sales",                   // library / folder

    // 1. Navigate to the folder (SharePoint.Contents is quicker than SharePoint.Files on big sites)
    Site     = SharePoint.Contents(SiteUrl, [ApiVersion = 15]),
    Parts    = Text.Split(FolderPath, "/"),
    Folder   = List.Accumulate(Parts, Site, (t, name) => t{[Name = name]}[Content]),

    // 2. Keep only real monthly files: Sales_YYYY-MM.xlsx (skips copies, notes, lock files)
    Files    = Table.SelectRows(Folder, each
                  Text.StartsWith([Name], "Sales_") and Text.EndsWith([Name], ".xlsx")
                  and Text.Length([Name]) = Text.Length("Sales_2027-01.xlsx")),
    WithMonth = Table.AddColumn(Files, "Month", each
                  Date.FromText(Text.Middle([Name], 6, 7) & "-01"), type date),

    // 3. Read the table called "Sales" from each workbook, and fix known column names
    Aliases  = {{"Sales Amount", "Revenue"}, {"Amount", "Revenue"}, {"Qty", "Units"}},
    Required = {"Date", "Region", "Product", "Units", "Revenue"},
    ReadOne  = (bin as binary) as table =>
        let
            Book    = Excel.Workbook(bin, true),
            Sales   = Book{[Item = "Sales", Kind = "Table"]}[Data],
            Renamed = Table.RenameColumns(Sales, Aliases, MissingField.Ignore),
            Shaped  = Table.SelectColumns(Renamed, Required, MissingField.UseNull)
        in
            Shaped,
    WithData = Table.AddColumn(WithMonth, "Data", each ReadOne([Content])),

    // 4. Expand and type
    Slim     = Table.SelectColumns(WithData, {"Month", "Name", "Data"}),
    Expanded = Table.ExpandTableColumn(Slim, "Data", Required),
    Typed    = Table.TransformColumnTypes(Expanded, {
                  {"Date", type date}, {"Region", type text}, {"Product", type text},
                  {"Units", Int64.Type}, {"Revenue", Currency.Type}, {"Name", type text}}),
    Renamed  = Table.RenameColumns(Typed, {{"Name", "Source file"}})
in
    Renamed
