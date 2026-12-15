# "Dictate" canvas app (Power Apps, standard connectors only)

One screen, made for an iPhone after a phone call. The lawyer taps the text box and uses the **keyboard microphone**
(iOS dictation works in many languages, so the note is captured in the lawyer's own language). No AI is needed:
the type and due date are one tap each.

Data source: the **Desk** list (SharePoint connector, standard). Pin the app to the iPhone home screen from Power Apps mobile.

> Why not a Power Automate button? The Power Automate mobile app reached end of support on 31 Aug 2026, and its
> home-screen widget stopped working. Microsoft's suggested alternative for running things from a phone is a Power App
> in Power Apps mobile.

## Controls
| Control | Purpose |
|---|---|
| `txtNote` (multi-line text input) | Dictated note |
| `galType` (horizontal gallery of buttons) | Call back · Follow-up · Missing documents · Offer sent · Deadline · To invoice · Matter task |
| `galDue` (buttons) | Today · Tomorrow · +3 days · Next week · Pick date |
| `dpDue` (date picker, hidden until "Pick date") | Exact date |
| `cmbClient` (combo box over Clients list) | Optional client |
| `btnSave` | Saves and clears the form |

## Key formulas
`galDue` items:
```
Table(
  {Label: "Today",     Due: Today()},
  {Label: "Tomorrow",  Due: DateAdd(Today(), 1, TimeUnit.Days)},
  {Label: "+3 days",   Due: DateAdd(Today(), 3, TimeUnit.Days)},
  {Label: "Next week", Due: DateAdd(Today(), 7, TimeUnit.Days)}
)
```

Move weekend dates to Monday (used in `btnSave`):
```
With({d: Coalesce(varDue, dpDue.SelectedDate)},
  Switch(Weekday(d, StartOfWeek.Monday), 6, DateAdd(d, 2, TimeUnit.Days), 7, DateAdd(d, 1, TimeUnit.Days), d))
```

`btnSave.OnSelect`:
```
Patch(Desk, Defaults(Desk), {
  Title: Left(First(Split(txtNote.Text, ".")).Value, 120),
  Notes: txtNote.Text,
  ItemType: {Value: varType},
  Channel: {Value: "dictation"},
  Due: With({d: Coalesce(varDue, dpDue.SelectedDate)},
         Switch(Weekday(d, StartOfWeek.Monday), 6, DateAdd(d, 2, TimeUnit.Days), 7, DateAdd(d, 1, TimeUnit.Days), d)),
  Status: {Value: "Open"},
  ClientRef: cmbClient.Selected.ClientRef
});
Notify("Saved", NotificationType.Success, 1500);
Reset(txtNote); Set(varType, "Follow-up"); Set(varDue, Blank())
```

Validation (`btnSave.DisplayMode`):
```
If(IsBlank(txtNote.Text) || IsBlank(varType) || (IsBlank(varDue) && IsBlank(dpDue.SelectedDate)), DisplayMode.Disabled, DisplayMode.Edit)
```
