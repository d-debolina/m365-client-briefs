"""MIRROR middleware: GET /api/my-tasks  (Azure Functions, Python v2 programming model).

Security model
- App Service authentication (Easy Auth) with Microsoft Entra is ON and set to "Require authentication",
  with "Allowed token audiences" = the API's Application ID URI. Unauthenticated calls never reach this code.
- The SPFx web part calls this API with AadHttpClient, so the token belongs to the signed-in manager.
- The function looks up that manager's Oracle username and returns ONLY their pending tasks, read-only.

MIRROR_MODE=mock  -> reads data/oracle_tasks_mock.json (default, for the demo)
MIRROR_MODE=oracle -> calls Oracle Fusion. get_oracle_token_for_user() is a placeholder: agree the
                      identity pattern with the client's Oracle admin first (see docs/oracle-identity.md).
"""
import json, logging, os, pathlib, urllib.request

import azure.functions as func

from mirror_core import NotMapped, caller_upn, load_user_map, my_pending_tasks, oracle_user_for, response_body

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)  # Easy Auth does the authentication
DATA = pathlib.Path(__file__).resolve().parents[1] / "data"


def get_oracle_token_for_user(oracle_user: str) -> str:  # pragma: no cover - environment specific
    raise NotImplementedError("Agree the per-user Oracle identity pattern first (docs/oracle-identity.md)")


def fetch_oracle_tasks(oracle_user: str) -> list:  # pragma: no cover - needs a real Oracle tenant
    base = os.environ["ORACLE_BASE_URL"]  # e.g. https://<pod>.fa.<region>.oraclecloud.com
    req = urllib.request.Request(
        f"{base}/bpm/api/4.0/tasks?status=ASSIGNED&limit=20",
        headers={"Authorization": f"Bearer {get_oracle_token_for_user(oracle_user)}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=8) as r:
        items = json.load(r).get("items", [])
    for t in items:  # the task list is the caller's own list; tag it so the shared filter works
        t.setdefault("assignee", oracle_user)
    return items


@app.route(route="my-tasks", methods=["GET"])
def my_tasks(req: func.HttpRequest) -> func.HttpResponse:
    try:
        upn = caller_upn(dict(req.headers))
        oracle_user = oracle_user_for(upn, load_user_map(DATA / "user_map.csv"))
        if os.environ.get("MIRROR_MODE", "mock") == "mock":
            all_tasks = json.loads((DATA / "oracle_tasks_mock.json").read_text(encoding="utf-8"))["items"]
        else:
            all_tasks = fetch_oracle_tasks(oracle_user)
        body = response_body(my_pending_tasks(all_tasks, oracle_user), req.params.get("lang", "en"))
        return func.HttpResponse(json.dumps(body, ensure_ascii=False), mimetype="application/json")
    except PermissionError:
        return func.HttpResponse(status_code=401)
    except NotMapped:
        # Not an error for the user: they simply have no Oracle approvals. The web part shows an empty state.
        return func.HttpResponse(json.dumps(response_body([])), mimetype="application/json")
    except Exception:  # never leak Oracle errors or stack traces to the browser
        logging.exception("my-tasks failed")
        return func.HttpResponse(json.dumps({"error": "Oracle tasks are unavailable right now"}), status_code=503,
                                 mimetype="application/json")
