# PORCH site plan

One **communication site** (`/sites/porch`), set as the organisation's home site later if it grows.
No custom code: out-of-the-box web parts only, so a small team can maintain it.

## Navigation (horizontal, max 6 items)
Home · News · Calendar · SOPs · People · Documents

## Pages and web parts
| Page | Web parts | Source |
|---|---|---|
| Home | Hero (3 tiles: latest news, SOPs, calendar) · News (Top story) · Events (Compact, next 14 days) · Quick links · People (leadership) | News pages, Company Calendar list |
| News | News (List layout, all posts) | Site pages of type News |
| Calendar | Events (Filmstrip, category filter) · List web part showing the Calendar view of Company Calendar | Company Calendar list |
| SOPs | Document library web part on the SOP library (view: by Area, current versions only) · Text: how to request a change | SOP library |
| People | One People web part per team (Leadership, Property Management, Restorations, Operations) · link to Microsoft 365 people search | Entra ID profiles |
| Org chart | Text explainer + People web parts in reporting order; the profile card's **Organization** view shows the live chain | Manager field in Entra ID |
| Documents | Document library web parts per team area | Shared Documents |

## Branding
- **Change the look → Theme**: a custom theme in brand colours (a SharePoint admin adds it with `Add-SPOTheme`), logo and header.
- **SharePoint brand center** (optional): central brand colours, fonts and images. Setting it up needs a Global Administrator;
  custom fonts also need the public CDN, which makes font files publicly reachable.

## What we deliberately don't build
- A custom org chart web part: the profile card already shows reporting lines once Manager is filled in Entra ID.
- Custom calendar code: the Events web part reads a SharePoint list with Start/End and Category.
