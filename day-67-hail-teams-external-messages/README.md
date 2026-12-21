# Day 67 · HAIL – Human-approved, Addressed, In Graph, Logged

**Short, personal Teams messages to contacts in other organisations, using only supported Microsoft Graph calls.** A
fictional shipbroking firm, **Contoso Chartering**, wants to tell a few hundred contacts about open vessels. HAIL first
measures how many of them can be reached at all (milestone 1), then gives the broker a small page to preview, tick and
send (milestone 2), with an email fallback, opt-outs and a log that prevents double sends.

> People, companies, vessels and domains are fictional. `graph_client.py` is a **sample, untested against a live tenant**.
> Everything else runs offline with a mock.

## What's inside
| Path | What it is |
|---|---|
| `data/contacts.csv` | 16 contacts in three groups: email known, email hidden, display name only (one duplicate) |
| `data/mock_graph.json` | mock answers for tenant lookup and chat creation |
| `data/opt_outs.csv`, `data/vessels.csv`, `data/template.txt` | opt-outs, vessels, message template |
| `scripts/hail.py` | resolve, feasibility report, message plan, paced and de-duplicated sending |
| `scripts/graph_client.py` | the real Graph calls (delegated, `Retry-After` on 429) |
| `app/` | small Flask page: preview, tick, send; dry run unless `HAIL_LIVE=1` |
| `docs/setup.md` | external access, permissions, order of tests, hosting |
| `scripts/make_data.py`, `scripts/diagram.py` | regenerate the data and the diagram |
| `tests/test_hail.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT) |

## How to use
1. `python scripts/hail.py` → 5 of 15 contacts reachable in Teams, 9 messages prepared, 3 "sent" in the dry run
2. `pip install -r app/requirements.txt`, then `python app/app.py` → http://127.0.0.1:5000 (dry run)
3. `python -m pytest tests` → 5 passed

Checked on Microsoft Learn on 21 Dec 2026: federated one-to-one chats with `POST /chats` (external members get the
`owner` role and a `tenantId`), an existing chat is returned instead of a second one, `ChatMessage.Send` is delegated
only, personal Microsoft accounts aren't supported, 1 message per second per user and per chat, "only send messages
that people will read", `findTenantInformationByDomainName`, external access settings and the trial-tenant block,
extra limits for tenants with only an `onmicrosoft.com` domain, and Exchange Online sending limits. Chatting with any
email address from the Teams client ("Chat with people not using Teams") is still marked **Preview** on Learn.
