# Day 65 · STAGE – Search sources, Template, Assemble, Ground-check, Export

**A Copilot Studio agent that turns "I need a deck on…" into a branded, fully cited PowerPoint file.**
A fictional energy company, **Contoso Renewables**, keeps its knowledge in SharePoint and Confluence. Employees ask
STAGE in Teams or Microsoft 365 Copilot; it researches with *their* permissions, shows an outline with a source on
every slide, waits for a yes, and then an agent flow calls an Azure Function that builds the .pptx from the brand
rules, checks for copied text and checks fonts and colours before the file lands in OneDrive.

> Everything here is fictional: company, people, numbers, URLs. The Azure Function is a **sample, not deployed**:
> test it in your own subscription first.

## What's inside
| Path | What it is |
|---|---|
| `data/knowledge/*.md` | four SharePoint documents (Q3 review, roadmap marked Confidential, case study, brand guidelines) |
| `data/confluence/*.md` | two Confluence pages with space permissions |
| `data/brand_rules.json` | fonts, colours, 4 templates (standard, board, sales, training), bullet limits, internal and blocked domains |
| `data/slide_plan_sample.json` | the JSON the agent sends to the Build deck tool after the outline is approved |
| `function/stage_core.py` | validate plan · similarity check · build deck (python-pptx) · brand check |
| `function/function_app.py` | Azure Functions HTTP wrapper (`POST /api/build-deck`) |
| `scripts/run_demo.py` | runs the whole pipeline offline → `out/STAGE-demo-deck.pptx`, `out/quality-report.md` |
| `scripts/make_data.py`, `scripts/diagram.py` | regenerate the data and the diagram |
| `docs/agent-instructions.md` | the agent's instructions |
| `docs/setup.md` | knowledge, connector, agent flow and channel setup, with the gotchas |
| `docs/test-prompts.csv` | 8 test prompts across three users with different access |
| `tests/test_stage.py` | 5 tests |
| `architecture.*` | diagram (PNG / SVG / editable DOT) |

## How to use
1. `pip install python-pptx pytest`
2. `python scripts/run_demo.py` → deck built, brand check clean, one quote flagged on slide 5, one External source
3. Remove the `sources` from a slide in `data/slide_plan_sample.json` and run it again: the build stops
4. `python -m pytest tests` → 5 passed

Checked on Microsoft Learn on 20 Dec 2026: SharePoint knowledge is answered with the user's delegated permissions
(Authenticate with Microsoft; manual auth needs `Sites.Read.All` + `Files.Read.All`, and fails silently without them);
Restricted SharePoint Search blocks SharePoint knowledge; the Confluence Cloud Copilot connector honours Confluence
space and page permissions and can be used as Copilot Studio knowledge; citations from knowledge can't be passed as
inputs to tools; publishing to Teams and Microsoft 365 Copilot needs a published agent and, for the org catalog, admin
approval; the "Generate code, graphs and documents" capability can make .pptx files but they're temporary; GPT-image-2
is generally available in Azure OpenAI (GPT-image-1/1.5 are limited-access preview). Credit rates: generative answer 2,
agent action 5, tenant graph grounding 10, agent flow actions 13 per 100; no charge for Microsoft 365 Copilot-licensed
users in Teams/Copilot. Prices: Copilot Credit pack \$200 per 25,000 per month (microsoft.com, Dec 2026).
