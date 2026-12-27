# TENDER flow design (agent flow or cloud flow)

Trigger: SharePoint **When a file is created (properties only)** in `Tenders/Incoming`, file name ends with `.zip`.

1. **Extract folder** (SharePoint) → `Tenders/Working/<tender-id>/`. Output is an array of items with `Id`, `Name`, `Path`, `IsFolder`, `Size`.
2. **Filter array**: `IsFolder` is false. (Folders are in the output too – this is where "Drawings/" used to break the loop.)
3. **Apply to each** file (concurrency 1 while testing, then up to 5):
   - `.zip` → Extract folder again into a sub-folder, append its files to the work list (one level only).
   - `.docx` / `.xlsx` → convert to PDF first (OneDrive for Business **Convert file**, or turn on code interpreter for the prompt).
   - PDF with 50+ pages → review in parts (split step: an Azure Function or a third-party connector).
   - **Get file content** with the item's **Id** (or **Get file content using path** with its **Path** – don't mix them up).
   - **Run a prompt** → `per-document-review` with the file content as the document input.
   - **Append to array variable** `reviews` the prompt's JSON. Also append a row to `manifest` (file, reached review yes/no, reason).
4. After the loop: **Run a prompt** → `tender-summary` with `string(variables('reviews'))`.
5. Create the **Tender review** item in a SharePoint list (status *Awaiting estimator review*) and attach the manifest.
6. **Start and wait for an approval** to the estimator, with the summary and the manifest.
7. Only if approved: create one **RFQ draft** per trade (Outlook **Draft an email message** or a list item) – nothing is sent by the flow.

Rules: test in a dev environment first, keep the agent and flows in a custom solution, and don't publish or import to
production without the owner's written go-ahead.
