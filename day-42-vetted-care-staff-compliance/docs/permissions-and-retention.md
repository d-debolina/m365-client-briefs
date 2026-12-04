# VETTED · permissions, privacy and retention

- **Least privilege**: managers see status (Valid / Expiring / ...) in the app, never the documents. Only HR opens files.
- **Sensitivity label** "HR Confidential" on the site (encryption optional); block external sharing on the site.
- **Background-check results**: store the certificate number, issue date and the outcome of your risk assessment, not extra copies of sensitive content you don't need. Check your local rules on how long you may keep them.
- **Retention** (Microsoft Purview retention labels): keep employee files for the period the client's legal/HR advisor sets after the person leaves, then review before deletion. The simplest version: the flow sets a "LeftOn" date when Status = Leaver and applies a label. Event-based retention and auto-apply policies need a higher Purview licence than basic manual labels, so check the client's plan before you promise them.
- **Audit**: the RunLog list + SharePoint version history show who verified what and when.
- **Test data only** while you build: the client asked for "dummy employee records" (use `data/*.csv`).
This isn't legal advice; agree retention periods and vetting rules with the client's HR/legal advisor.
