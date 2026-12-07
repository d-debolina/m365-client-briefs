"""MIRROR core logic: who is calling, which Oracle user is that, and which tasks may they see.

Kept free of Azure imports so it can be unit-tested. The Azure Function in function_app.py is a thin wrapper.
"""
import base64, csv, json, pathlib

# Only these fields leave the API. Everything else from Oracle stays behind (read-only, least data).
SAFE_FIELDS = ("number", "title", "category", "priority", "createdDate", "detailsUrl")


class NotMapped(Exception):
    """The signed-in Entra user has no Oracle username in the map."""


def caller_upn(headers: dict) -> str:
    """Read the signed-in user from App Service authentication (Easy Auth).

    Easy Auth validates the Entra token before our code runs and injects x-ms-client-principal
    (Base64 JSON). We never trust a user name sent in the query string or body.
    """
    raw = headers.get("x-ms-client-principal") or headers.get("X-MS-CLIENT-PRINCIPAL")
    if not raw:
        raise PermissionError("No authenticated principal (is App Service authentication on?)")
    principal = json.loads(base64.b64decode(raw))
    claims = {c["typ"]: c["val"] for c in principal.get("claims", [])}
    for key in ("preferred_username", "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/upn", "upn"):
        if claims.get(key):
            return claims[key].lower()
    raise PermissionError("Token has no user principal name claim")


def load_user_map(path: pathlib.Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return {r["entra_upn"].lower(): r["oracle_username"] for r in csv.DictReader(f)}


def oracle_user_for(upn: str, user_map: dict) -> str:
    user = user_map.get(upn.lower(), "")
    if not user:
        raise NotMapped(upn)
    return user


def my_pending_tasks(all_tasks: list, oracle_user: str, limit: int = 20) -> list:
    """Pending (ASSIGNED) tasks for this one user, newest first, trimmed to SAFE_FIELDS."""
    mine = [t for t in all_tasks if t.get("assignee") == oracle_user and t.get("state") == "ASSIGNED"]
    mine.sort(key=lambda t: t["createdDate"], reverse=True)
    return [{k: t[k] for k in SAFE_FIELDS if k in t} for t in mine[:limit]]


def response_body(tasks: list, lang: str = "en") -> dict:
    """Small, predictable payload for the web part. The web part localises labels itself."""
    return {"count": len(tasks), "lang": "ar" if lang.lower().startswith("ar") else "en", "tasks": tasks}
