# TRIAGE · ALM checklist (what "solution-aware" means in practice)

- One solution, one publisher prefix (`triage_`). Custom connector, flows, prompt, tables, agent and Office Script reference all inside it.
- **Connection references** for Outlook, SharePoint, Excel, Dataverse, Teams and the custom connector. Use a service account for the shared mailbox and the API key connection.
- **Environment variables** for every value that changes per environment (mailbox, host, channel, report-type JSON).
- API key stored as a **secret environment variable backed by Azure Key Vault** where available; otherwise in the connection only, never in a flow.
- Pipelines Dev → Test → Prod. Pipelines need **managed environments** as targets; check the licence impact for users of apps in managed environments.
- Test pack: forward the 12 sample emails (`data/sample_emails.json` describes them) to the Test mailbox and compare the results with `data/decisions.json`.
