# Computer use tool: recorder portal (no API)

Only for public sites the firm is allowed to automate. Check each site's terms of use first.
**Never point computer use at a subscription data service whose licence forbids automated access**; use its official export or API instead.

Settings: access control ON (allow only the recorder domain and Microsoft Edge), Enforce HTTPS ON,
dedicated machine with a least-privilege account, human supervision email set to the pre-pro team lead.

Inputs: `parcel_id`, `assignment_id`

Instructions:
1. Open https://recorder.lakeview-county.example/search (fictional URL; use your county's).
2. Choose **Search by parcel** and enter {parcel_id}. Select **Search**.
3. Open the most recent **Warranty deed** or **Special warranty deed** in the results.
4. Download the document image as PDF.
5. Return JSON only: `{"document_type": "...", "recorded_date": "YYYY-MM-DD", "book_page": "...", "download_name": "..."}`.
6. If there are no results, or more than one deed on the same date, return `{"status": "needs_review"}` and stop. Do not pick one.
