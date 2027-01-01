"""Azure Function (Python v2 model) that exposes the CHORUS checker as POST /api/check.

The Checker child agent calls an agent flow; the agent flow calls this endpoint with the extracted
fields and gets compact JSON back. Protect it with Microsoft Entra authentication (App Service
Authentication) and call it from the flow with the HTTP with Microsoft Entra ID connector,
not with a function key pasted into the flow.

Deploy: copy scripts/chorus_check.py and data/rules.json next to this file (see README).
"""
import json
import azure.functions as func
import chorus_check as cc

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)  # Entra auth sits in front of the app


@app.route(route="check", methods=["POST"])
def check(req: func.HttpRequest) -> func.HttpResponse:
    try:
        extracted = req.get_json()
        findings = cc.check(extracted)
        body = {"case_id": extracted.get("case_id"), "findings": findings,
                "route": cc.route(extracted, findings)}
        return func.HttpResponse(json.dumps(body), mimetype="application/json")
    except (ValueError, KeyError) as e:
        return func.HttpResponse(json.dumps({"error": f"bad input: {e}"}), status_code=400,
                                 mimetype="application/json")
