"""Azure Functions (Python v2 model) wrapper for STAGE. SAMPLE, NOT DEPLOYED: test in your own subscription first.

POST /api/build-deck   body: {"plan": {...}}   -> 200 {"fileName", "contentBase64", "issues", "brand"} or 422 {"issues"}

The agent flow in Copilot Studio calls this through a custom connector secured with Microsoft Entra ID
(App Service authentication). The flow, not this function, saves the file to the user's OneDrive or a
SharePoint library, so the function never needs Graph permissions.
Brand rules are read from BRAND_RULES_PATH (default: brand_rules.json next to this file).
"""
import base64, json, os, pathlib, re

import azure.functions as func

from stage_core import build_deck, brand_check, validate_plan

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)
RULES = json.loads(pathlib.Path(os.environ.get("BRAND_RULES_PATH", pathlib.Path(__file__).with_name("brand_rules.json"))).read_text())


@app.route(route="build-deck", methods=["POST"])
def build(req: func.HttpRequest) -> func.HttpResponse:
    try:
        plan = req.get_json()["plan"]
    except (ValueError, KeyError):
        return func.HttpResponse(json.dumps({"error": "Body must be JSON with a 'plan' object"}), status_code=400,
                                 mimetype="application/json")
    issues = validate_plan(plan, RULES)
    if any(i["severity"] == "error" for i in issues):
        return func.HttpResponse(json.dumps({"issues": issues}), status_code=422, mimetype="application/json")
    deck = build_deck(plan, RULES)
    name = re.sub(r"[^A-Za-z0-9 _-]", "", plan["title"])[:60].strip() + ".pptx"
    return func.HttpResponse(json.dumps({
        "fileName": name,
        "contentBase64": base64.b64encode(deck).decode(),
        "issues": issues,
        "brand": brand_check(deck, RULES),
    }), mimetype="application/json")
