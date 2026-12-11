# CANOPY – request form, flow and sharing setup

## Two places, two audiences
| | Internal "Carport Designs" library | Customer "Design Catalog" site |
|---|---|---|
| Content | Original drawings, sealed PDFs | Watermarked, flattened previews only |
| Columns | All, incl. client, job number, sealed | Type, size, wind, snow load, region |
| Who | Engineering team | Invited customers (guests, Read) |
| External sharing | Off | New and existing guests (sign-in or one-time code), no "Anyone" links |

Why not one library with "can't download" links? Per-link *Can't download* depends on every person choosing it every time, and the site-wide **block download policy** needs SharePoint Advanced Management (included when at least one user has a Microsoft 365 Copilot licence, or via the Plan 1 add-on on qualifying enterprise plans). Separate previews work on any plan, and the originals are simply never in the shared site.

## Request form (Microsoft Forms, "Anyone can respond")
Questions: Design ID (text, pre-filled link from the catalog page), company, contact name, email, phone,
site address, city/state, required wind speed (mph), ground snow load (psf), exposure category (B/C/D),
width × length needed, notes.

- Forms with a **file upload** question can't be set to *Anyone can respond*. If customers need to send a site plan,
  add a OneDrive/SharePoint **file request** link as text in the form.
- Pre-filled links: Forms → *Get pre-filled URL*, then build `…&r<questionId>=CP-014` per design in a catalog page button.

## Flow (Power Automate, standard connectors)
1. *When a new response is submitted* → *Get response details*.
2. *Get files (properties only)* from **Carport Designs** where `DesignID eq '<id>'` → original + job number for the engineer.
3. *Create item* in a **Design Requests** list (internal site): status *New*, requested design, customer, site details, link to original.
4. Post an adaptive card to the engineering channel in Teams; send the customer a "we've got it" email (no attachment).
5. When an engineer sets status to *Sealed*, a second flow emails the customer and puts the new sealed set in a per-customer folder
   shared with that customer only (or sends it through your normal delivery process).

All of this uses standard connectors (Forms, SharePoint, Teams, Outlook), so Microsoft 365 licences cover it – no Power Automate Premium.

## Tagging the back catalogue
- Small batch first (the brief asks for this): run `scripts/canopy.py check` on the CSV, fix, upload, review with the client.
- Bigger batches: **autofill columns** can read each PDF and fill the columns (pay-as-you-go via an Azure subscription, or included for
  Microsoft 365 Copilot users). Test on a few scanned drawings first – they may need OCR before the AI can read them. Always spot-check engineering values.
