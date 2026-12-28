# Power Apps canvas app – key formulas (Power Fx)

Three screens: **My requests** (gallery), **New request** (form), **Request details** (status timeline).

## App.OnStart (or named formulas)
```
Set(varMe, User().Email);
ClearCollect(colDepts, Departments);
```

## My requests gallery – Items
```
SortByColumns(
    Filter('Purchase Requests', 'Created By'.Email = varMe),
    "Created", SortOrder.Descending)
```
Delegable on SharePoint (equality on a person column's Email is delegable). Item-level permissions also stop
people reading other people's requests, so the filter is a convenience, not the security.

## Total label on the form
```
Value(DataCardValue_Qty.Text) * Value(DataCardValue_Price.Text)
```

## Submit button – OnSelect
```
If(
    IsBlank(DataCardValue_Justification.Text) || Value(DataCardValue_Qty.Text) < 1,
    Notify("Please add a justification and a quantity of at least 1.", NotificationType.Error),
    Patch('Purchase Requests', Defaults('Purchase Requests'), {
        Title: DataCardValue_Title.Text,
        Department: DataCardValue_Dept.Selected,
        Quantity: Value(DataCardValue_Qty.Text),
        UnitPrice: Value(DataCardValue_Price.Text),
        Total: Value(DataCardValue_Qty.Text) * Value(DataCardValue_Price.Text),
        Supplier: DataCardValue_Supplier.Text,
        Justification: DataCardValue_Justification.Text,
        Status: {Value: "Pending manager"}
    });
    Notify("Submitted. You'll get a Teams message when it's decided.", NotificationType.Success);
    Navigate(scrMyRequests)
)
```

## Status pill colour
```
Switch(ThisItem.Status.Value,
    "Approved", ColorValue("#15803D"),
    "Rejected by manager", ColorValue("#B91C1C"),
    "Rejected by finance", ColorValue("#B91C1C"),
    ColorValue("#A16207"))
```
