# VETTED · canvas app and HR dashboard

Canvas app (tablet layout) on the SharePoint lists, added as a **Teams tab** in the HR team.

Screens
1. **Dashboard**: four tiles (Not cleared to work · Expired · Expiring in 30 days · Pending review), a bar of status counts per team, and "next 10 expiries".
2. **People**: gallery of Employees with a red/amber/green badge from the Compliance Register.
3. **Employee**: requirement checklist for the role, each line showing status and expiry, plus the file list (HR only).
4. **Verify**: preview the uploaded PDF, then Verify / Reject with comment (calls flow 2).

Key formulas
- Badge colour: `Switch(ThisItem.Status.Value, "Valid", Color.Green, "Expiring", Color.Orange, Color.Red)`
- Not-cleared tile: `CountRows(Filter(Employees, !ClearedToWork, Status.Value in ["Onboarding","Active"]))`
- Delegation: keep filters on indexed columns (Status, Employee) and the lists under 5,000 items per view; the register is about 8 rows per person.

Power BI (optional): one report on the Compliance Register for trends (expiries per month, average days to verify). Only needed if leadership wants history; the app tiles cover day-to-day work.
