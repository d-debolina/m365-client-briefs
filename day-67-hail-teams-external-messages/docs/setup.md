# Setup

## 1. Your tenant
- Teams admin center → **Users → External access**: the domains you write to must be allowed (default: all domains).
- Send from your **own domain**, not `onmicrosoft.com`: tenants that only have the default domain get extra outbound limits in Teams.
- Trial tenants are cut off by default: `ExternalAccessWithTrialTenants` is **Blocked** unless both sides change it.

## 2. App registration (Microsoft Entra ID)
Single tenant, web app, delegated permissions only:

| Scope | Why |
|---|---|
| `User.Read` | find the broker's own user ID |
| `Chat.Create` | open or find the one-to-one chat |
| `ChatMessage.Send` | send as the signed-in broker |
| `Mail.Send` | email fallback |
| `CrossTenantInformation.ReadBasic.All` | does this domain belong to a Microsoft 365 organisation? (admin consent) |

There is no application permission for sending normal chat messages. The person who signs in is the sender, by design.

## 3. Milestone 1, in this order
1. Send yourself a message in a second organisation you control.
2. Try `POST /chats` with the work address + `tenantId`. Learn's external example uses the **object ID** + `tenantId`,
   and its address example is for colleagues, so prove this combination before you promise a number.
3. Run 20–30 real contacts, write down the result and the reason for each.
4. Agree the pass mark before you start (for example 60%).

## 4. Hosting (milestone 2)
- App Service (Linux, Python), startup command `gunicorn --chdir app app:app`, built-in authentication with Microsoft Entra ID,
  token store on, unauthenticated requests redirected to sign-in, only named users assigned to the app.
- Add the Graph scopes to the sign-in request so the token reaches the app in `X-MS-TOKEN-AAD-ACCESS-TOKEN`.
- Settings: `HAIL_SECRET` (from Key Vault), `HAIL_LOG`, and only at the very end `HAIL_LIVE=1`.
- Before going live: store the resolved chat IDs instead of resolving on each page load, keep the log and opt-outs in
  Azure Table storage, and send from a background job if a batch takes longer than a web request should.

## 5. First live run
5–10 people who know it's coming. Check their screen, not only your log: a `201` says Teams took the message, not that
the other person accepted the chat.
