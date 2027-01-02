# WRENCH: the mobile app, AI prompt and flows

## 1. Canvas app: scan a QR code and report a problem
Barcode reader control (`BarcodeReader1`, Scanning mode *Automatically scan*). It opens the native scanner
in Power Apps mobile on Android, iOS and Windows. It doesn't scan in a web browser.

`BarcodeReader1.OnScan`
```
With(
    { parts: Split(First(BarcodeReader1.Barcodes).Value, "|") },
    If(
        CountRows(parts) = 3 && First(parts).Value = "WRENCH",
        Set(varAsset, LookUp(Assets, 'Asset ID' = Last(parts).Value));
        Navigate(scrReport),
        Notify("This QR code isn't a WRENCH asset label.", NotificationType.Warning)
    )
)
```
On `scrReport`: description (text), photo (Add picture), and a Submit button that `Patch`es `Requests` with
site and asset pre-filled. Offer a *No QR code? Pick the site* fallback for broken or missing labels.

## 2. AI prompt: classify the request (Prompt builder, basic model)
Inputs: `Description` (text), `AssetType` (text). Output: JSON.

```
You triage facilities maintenance requests. Choose exactly one category code from this list:
ELE Electrical, PLB Plumbing, HVA HVAC, SEC Security & access, CLN Cleaning & waste,
BLD Building fabric, SAF Health & safety, PPM Preventive maintenance, CAP Capital project.
If anything suggests danger to people (sparks, exposed wires, gas, fire, injury), choose SAF.
If you can't tell, choose UNC. Don't guess.
Return JSON only: {"category": "<code>", "confidence": <0-1>, "reason": "<max 15 words>"}

Asset type: {AssetType}
Request: {Description}
```
Test it with the 42 rows in `data/requests.csv` (testing in Prompt builder is free) and compare with the
`true_category` column. `scripts/wrench_rules.py` gives you the keyword baseline to compare against.

## 3. Cloud flows
| Flow | Trigger | What it does |
|---|---|---|
| WRENCH – Intake | Dataverse: request added | Run the prompt → set AI category and confidence. Below 0.7 confidence or `UNC` → status *Needs triage*. Duplicate check (same asset, open, 7 days, similar text) → set *Possible duplicate of* and tell the requester. Set SLA due from the category. |
| WRENCH – Approve | Dataverse: status = Pending approval | Pick the approver tier from `rules.json` (cost and category). Teams approval. Approved → create a `wrn_workorder` and notify the team. `SAF` skips approval. |
| WRENCH – Overdue | Recurrence, every hour | Requests past SLA due and not closed → Teams message to the team lead, daily digest to the facilities manager. |
| WRENCH – Budget watch | Recurrence, daily | Committed ÷ annual budget ≥ warning ratio → message to Finance. |

Associate the automated flows with the WRENCH app (Power Automate → flow details → associate with app) so
they run in the app's licence context.

## 4. Search
Turn on **Dataverse search** for the environment and add Requests, Assets, Work orders and Projects to it.
Users search across all four from the model-driven app's search box.

## 5. Dashboards (Power BI)
Pages: open work by site and status, overdue by team, requests by category over time, budget vs committed
vs spent with a simple cash-flow forecast (committed spread over planned work order dates), and the risk
matrix. Filters: site, region, category group, status.
