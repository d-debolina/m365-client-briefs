# Setting up STAGE (checked on Microsoft Learn, 20 Dec 2026)

## 1. Knowledge
- **SharePoint:** add the site URLs as knowledge (generative orchestration: up to 25 URLs). Keep the agent on
  **Authenticate with Microsoft** so answers are trimmed to what the signed-in user can open.
  If you switch to manual authentication, add `Sites.Read.All` and `Files.Read.All` to the app registration *and*
  the agent's scopes. Missing scopes fail silently: the agent just finds nothing.
- **Restricted SharePoint Search** blocks SharePoint knowledge completely. Check it's off, or the sites are allowed.
- **Confluence:** an admin deploys the **Confluence Cloud Copilot connector** in the Microsoft 365 admin center
  (OAuth app in the Atlassian developer console, service account with read access). Keep the default
  *Only people with access to content in the data source*. Then add the connector as knowledge in Copilot Studio.
  With manual authentication, the scope `ExternalItem.Read.All` is also needed.
- **Tenant graph grounding with semantic search:** better retrieval, needs a Microsoft 365 Copilot licence in the
  tenant and costs 10 Copilot Credits per message for unlicensed users.
- **Web search:** the Web Search setting sends a short keyword query (not the whole prompt) to Bing.
  Bing is a global service, so no data boundary applies. Get the client's sign-off before switching it on.

## 2. Build deck tool
1. Deploy `function/` to an Azure Function (Python), add `brand_rules.json` and turn on App Service
   authentication with Microsoft Entra ID.
2. Create a custom connector for `POST /api/build-deck` (OAuth 2.0, Entra ID).
3. In Copilot Studio create an **agent flow**: trigger *When an agent calls the flow* (input: plan as text) →
   call the connector → *Create file* in the user's OneDrive (`/STAGE/`) or a SharePoint "Generated decks" library →
   *Create sharing link* (organisation, view) → respond to the agent with the link and the issues.
4. Add the flow to the agent as a tool named **Build deck**, with a clear description.

## 3. Publish
Publish once, then **Channels → Microsoft Teams and Microsoft 365 Copilot → Add channel**, with
*Make agent available in Microsoft 365 Copilot* ticked. Share with a pilot group first; showing it to the whole
organisation needs admin approval.

## 4. Alternative for a quick MVP
The **Generate code, graphs and documents** capability (formerly code interpreter) can create a .pptx itself.
Good for a first demo, but files are temporary in the session, images it makes don't render in the Teams and
Copilot channel, and it can't open files with data protection. For brand-exact decks use the Function.
