# m365-client-briefs

Sample data, scripts and templates for the **"Real client brief → build"** series on Medium
by Debolina Das Gupta: <https://medium.com/@debolinad>

Every folder matches one **Day** in the series. Each Day starts from a real (anonymised) request
seen on a freelance marketplace and rebuilds it with Microsoft 365, Power Platform, Copilot Studio and Azure.

> All names, companies, CVs, policies and numbers in this repo are **fictional**. Use a developer tenant.

| Day | App | What you build | Folder |
|---|---|---|---|
| 1 | **ATLAS** – Annual Timeline of Leadership Activities & Schedules | Year-at-a-glance leadership calendar: canvas app on one SharePoint list, as a Teams tab, standard licences only | `day-01-atlas-leadership-calendar` |
| 2 | **SPRINKLE** – Site & Property Reports, INspections, Kit for Landscape Experts | Offline iPad inspection app with branded PDF reports | `day-02-sprinkle-field-inspections` |
| 3 | **GRANT** – Generic Routing, Approvals, Numbering & Tracking | One reusable approval engine for 16 nonprofit forms: Dataverse approval matrix, delegation, budget check, audit log, pipelines | `day-03-grant-approval-engine` |
| 4 | **QUOTA** – Quote-Of-Today Assistant | Copilot Studio agent inside a model-driven app that reads and writes Dataverse | `day-04-quota-estimate-agent` |
| 5 | **TRACE** – Trusted Retrieval with Answers, Citations & Evaluation | Permission-trimmed AI answers over SharePoint (SPFx + Azure Functions + Copilot Retrieval API) | `day-05-trace-sharepoint-ai-search` |
| 6 | **HIRE** – HR Intake, Requisition & Enrolment | HR Service Centre with multistage approvals | `day-06-hire-hr-service-centre` |
| 7 | **MATCH** – Making Applicants & Talent Click | Score every CV against a vacancy with AI prompts | `day-07-match-cv-shortlist` |
| 8 | **WARDEN** – Watch, Audit, Restrict & Detect ENterprise agents | Inventory, risk rules and a runtime guard for Copilot Studio agents | `day-08-warden-agent-guard` |
| 9 | **SCOUT** – Survey, Classify, Order Use-cases, Then build | AI agent readiness audit kit | `day-09-scout-agent-readiness-audit` |
| 10 | **TRIAD** – Three Routed, Independent Agents, Delivered | Multi-agent Copilot Studio: child vs connected agents with shared state | `day-10-triad-multi-agent` |
| 11 | **SHELF** – Sync, Health, Explorer & Library Fixes | File server to SharePoint: readiness scan, sync and Copilot fixes | `day-11-shelf-fileserver-to-sharepoint` |
| 12 | **PARCEL** – Parse, Assemble, Route, Check, Emit, Log | Outlook emails to a REST API with AI extraction, schema checks and retries | `day-12-parcel-email-to-api` |
| 13 | **SHIELD** – Simulate, Hunt, Inform, Enforce, Label, Dashboard | Purview DLP rollout kit for the Copilot era | `day-13-shield-purview-dlp-copilot` |
| 14 | **LEDGER** – Lookup, Engage, Document, Guide, Escalate, Report | Fintech onboarding agent: SharePoint knowledge + custom CRM connector + governance | `day-14-ledger-fintech-crm-agent` |
| 15 | **MOVER** – Map, Organise, Verify, Export, Redirect | WordPress intranet to SharePoint: IA, term set, PnP migration script | `day-15-mover-wordpress-to-sharepoint` |
| 16 | **BRIDGE** – Bound to Role, Identity & Data, Guarded End-to-end | Copilot Studio agent in any web app with SSO, signed context and per-user MCP tools | `day-16-bridge-agent-in-any-web-app` |
| 17 | **CARGO** – Cloud Attachments Routed to Guarded Objects | Power Pages large file uploads with Azure Blob Storage | `day-17-cargo-power-pages-large-files` |
| 18 | **PLAZA** – People, Links, Announcements, Zones, Analytics | Cluttered team site to modern intranet: audit, IA, home page, launch | `day-18-plaza-modern-intranet-redesign` |
| 19 | **VAULT** – Validate, Archive, Unify, Legal-hold, Trace | Third-party archive into Purview eDiscovery with Graph automation and hash checks | `day-19-vault-third-party-archive-purview` |
| 20 | **PITCH** – Personalised, Inspected, Tailored, Checked, Human-sent | AI-drafted B2B outreach from Excel with Outlook drafts and human review | `day-20-pitch-b2b-outreach-drafts` |
| 21 | **LIFT** – Locate, Inspect, Flatten, Transform | Classic to modern SharePoint: wave planner, PnP in-place, ShareGate restructure | `day-21-lift-classic-to-modern` |
| 22 | **PROOF** – Prompt, Review, Own, Organise, Finalise | Reviewing AI-generated Power Automate specs before Copilot builds them | `day-22-proof-review-copilot-flow-spec` |
| 23 | **TALLY** – Track, Assign, List, Log, Yes/no-go | Microsoft Lists validation tracker for an Azure migration | `day-23-tally-migration-validation-tracker` |
| 24 | **BATON** – Build, Assert, Test, Own, Note | Dataverse implementation spec, test matrix, CLI checks and handoff pack | `day-24-baton-dataverse-spec-tests-handoff` |
| 25 | **ECHO** – Embedded, Cross-tenant-safe, Handoff-ready Operator | Multi-tenant AI support copilot with tenant isolation tests and human handoff | `day-25-echo-multitenant-support-copilot` |
| 26 | **CLEAR** – Catalogue, Lock down, Establish one version, Approve AI work, Review | Getting a small firm's AI use under control: tool discovery, AI policy with human sign-off, one version per process, folder lockdown list | `day-26-clear-ai-use-governance` |
| 27 | **STAMP** – Submit, Template, Assemble, Make PDF | One PDF per Microsoft Forms response with standard connectors (plus a premium Word-template route) | `day-27-stamp-forms-to-pdf` |
| 28 | **SWEEP** – Scan, Weigh, Elect, Evacuate, Prove | 1.5 TB SharePoint/OneDrive duplicate cleanup: Graph inventory, hash-based plan, quarantine before delete | `day-28-sweep-sharepoint-onedrive-cleanup` |
| 29 | **NUDGE** – Next steps, Updates, Due dates, Gentle follow-ups, Evidence | Copilot Studio sales coach without a CRM: SharePoint lists as CRM-lite, saved commitments and Teams follow-up cards on the right day | `day-29-nudge-sales-next-step-agent` |
| 30 | **CREW** – Capacity, Resources, Equipment & Weeks | Dataverse resource board: plug-ins that keep a locked plan locked (even in Excel), a tested planning engine, Teams unlock approvals, pipelines | `day-30-crew-dataverse-resource-board` |
| 31 | **PROBE** – Prove Records Obey Boundaries End-to-end | Security review of a Copilot Studio agent over Salesforce health data: per-user access, prompt-injection tests, leak checker, hardening checklist | `day-31-probe-copilot-salesforce-access-review` |
| 32 | **HAUL** – Hash-checked, App-only, Unattended, Logged | Unattended file uploads from many RMM-managed PCs to one SharePoint library: certificate auth, write on one library only, hash-based skip, exit codes | `day-32-haul-rmm-files-to-sharepoint` |
| 33 | **DOCKET** – Document sets, Oversight, Cases, Keys, External access, Tracking | Client, retainer and case hub on SharePoint: document set per case, ethical wall, guest-only share site, allocation dashboard | `day-33-docket-client-case-hub` |
| 34 | **SWITCH** – Scope, Wave-pilot, Import, Test, Cut over, Hand over | Google Workspace to Microsoft 365 Business Premium for six people: EAC Gmail batch, Migration Manager, one-user pilot, rollback, security baseline, proven backup restore | `day-34-switch-google-to-m365` |
| 35 | **TETHER** – Tunnelled, Entra-Trusted Host Execution Relay | A Windows app's local MCP server in Microsoft 365 Copilot and Copilot Studio through API Management and Azure Relay: no inbound ports, role-filtered tools, two-step confirmation for changes | `day-35-tether-copilot-local-mcp-bridge` |
| 36 | **ATRIUM** – Approvals, Templates, Records, Institutional knowledge, Unified hubs, Modules | Bilingual institution-wide platform on SharePoint hubs and Power Platform: one information model, one approval engine, gap-free correspondence numbers, AI last | `day-36-atrium-institutional-platform` |
| 37 | **CLERK** – Classify, Label, Extract, Route, Keep | Copilot Studio + SharePoint filing: AI fills metadata, a person fills only the gaps in Teams, editable routing rules move each file to the right library with a log | `day-37-clerk-metadata-filing-agent` |
| 38 | **ATTIC** – Audit, Target, Transfer, Inherit, Close | Leaving Exchange Online public folders before EWS switches off: inventory, decision matrix, intake addresses kept, EWS calendar feed moved to Graph with RBAC for Applications, lock and retention check | `day-38-attic-public-folders-ews-exit` |
| 39 | **GUIDE** – Grounded, Up-to-date, Indexed, Dated Evidence | Cited, dated RAG for travel advisors: five sources in one PostgreSQL store (full-text + pgvector, RRF), role trim before retrieval, freshness rules, expert finder in SQL, evaluation set | `day-39-guide-travel-knowledge-assistant` |
| 40 | **TRUSS** – Tied Records, Unified Systems, Secure roles | Contractor operations hub: Dataverse job registry joining CRM, project management and accounting, idempotent webhook upserts, role workspaces, four-level Power Pages portal, Power BI with RLS | `day-40-truss-contractor-operations-hub` |
| 41 | **DEED** – Discover, Extract, Evidence, Deliver | Appraisal pre-production agent: county APIs, computer use for a portal with no API, every source file kept with a hash in SharePoint, an extraction prompt that returns page + quote, reconcile rules that never guess, and a Teams review card for conflicts | `day-41-deed-appraisal-prep-agent` |
| 42 | **VETTED** – Verify, Expiries, Training, Timely alerts, Employee files, Dashboard | HR compliance for a home care agency on standard licences: digital employee files, application intake with request-files links, a rules list HR edits, a daily check that sets "cleared to work", one digest per manager and a Teams dashboard | `day-42-vetted-care-staff-compliance` |
| 43 | **TRIAGE** – Type-match, Read, Inspect, Act, Guard, Escalate | MSP email reports to tickets: report types as data, prompt for PDFs and Office Scripts for Excel, validation before writing, idempotency keys, Try/Catch exception cards, and one OpenAPI custom connector shared by the flow and a Copilot Studio agent | `day-43-triage-msp-report-automation` |
| 44 | **ANCHOR** – Align, Network, Control, Harden, Observe, Record | Copilot Studio set up next to an existing Azure estate: Dev/Test/Prod managed environments, VNet subnet delegation in paired regions, data policies for knowledge and channels, pay-as-you-go billing policies, Key Vault secrets, Application Insights over private link, and a 24-control gap check you rerun until there are no High gaps | `day-44-anchor-copilot-studio-azure-alignment` |
| 45 | **GAUGE** – Gates, Approvals, Updates, Grounded Evidence | A scheduled Microsoft 365 Copilot agent for a PM without admin rights: daily brief from mail, Teams and files, weekly gate check with Met / Not met / Unable to verify, "sounds good" never counts as approval, plays cited by ID, and a reference gate check to test the agent against | `day-45-gauge-copilot-gate-assistant` |
| 46 | **MIRROR** – Multilingual Intranet, Right-to-left, Read-only approvals, One sign-in, Roll-out | Bilingual (Arabic RTL + English) SharePoint intranet: home site plus five department sites from one site template, multilingual pages, and an SPFx "My Oracle tasks" web part that shows each manager only their own pending approvals through an Easy Auth Azure Function | `day-46-mirror-bilingual-intranet-oracle-tasks` |
| 47 | **INDEX** – Identify, Name, Describe, Expose, eXamine | Supplier document site: 12 site columns, two content types, a Suppliers lookup list, confidential pricing library, 20 saved views provisioned from CSV with PnP PowerShell, naming standard, and an acceptance check for findability and permissions | `day-47-index-supplier-document-site` |
| 48 | **REMIND** – Register, Email, Merge, Inspect, Never-twice, Document | Monthly filing reminders to ~1,000 clients with Power Automate after a move to Microsoft 365: Excel register, templates per country and return type, To + CC per client, approval before the bulk send, a unique key per email so a re-run never sends twice, bounce tracking, and a dry-run planner that checks the sending and flow-action limits | `day-48-remind-monthly-client-reminders` |
| 49 | **PORTER** – Profile, Order, Remap, Transfer, Evidence, Retire | Alfresco Content Services to SharePoint Online in waves: read-only REST/CMIS inventory, an assessment that holds back blockers (invalid names, 400-character paths, 250 GB files, unmapped ACLs), content model and permission mapping, PnP provisioning, Migration API transfer and per-wave validation of counts, sizes and versions | `day-49-porter-alfresco-to-sharepoint` |

## Licence
Content: CC BY 4.0. Code: MIT.
