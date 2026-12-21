"""The real Microsoft Graph calls behind HAIL. Delegated permissions only. SAMPLE: untested against a live tenant.

Scopes: User.Read, Chat.Create, ChatMessage.Send, Mail.Send, CrossTenantInformation.ReadBasic.All (admin consent).
"""
import time
import requests

BASE = "https://graph.microsoft.com/v1.0"

class Graph:
    def __init__(self, token):
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"
        self._me = None

    @property
    def me(self):
        if self._me is None:
            self._me = self._call("GET", "/me?$select=id").json()["id"]
        return self._me

    def _call(self, method, path, body=None, ok_missing=False):
        for attempt in range(4):
            r = self.s.request(method, BASE + path, json=body, timeout=30)
            if r.status_code != 429:                 # only throttled calls are safe to repeat automatically
                break
            time.sleep(int(r.headers.get("Retry-After", 2 ** attempt)))
        if ok_missing and r.status_code == 404:
            return None
        if not r.ok:
            raise RuntimeError(f"{r.status_code} {r.json().get('error', {}).get('code', '')}" if r.content else str(r.status_code))
        return r

    def find_tenant(self, domain):
        r = self._call("GET", f"/tenantRelationships/findTenantInformationByDomainName(domainName='{domain}')", ok_missing=True)
        return r.json()["tenantId"] if r else None

    def create_chat(self, email, tenant_id):
        """Returns the existing chat if there is one. Learn's federated example uses the user's object ID;
        whether the work address is accepted together with tenantId is exactly what milestone 1 must test."""
        member = lambda ref, **extra: {"@odata.type": "#microsoft.graph.aadUserConversationMember", "roles": ["owner"],
                                       "user@odata.bind": f"{BASE}/users('{ref}')", **extra}
        try:
            r = self._call("POST", "/chats", {"chatType": "oneOnOne", "members": [member(self.me), member(email, tenantId=tenant_id)]})
            return r.json()["id"], "chat ready"
        except RuntimeError as e:
            return None, str(e)

    def send_chat(self, chat_id, text):
        return self._call("POST", f"/chats/{chat_id}/messages", {"body": {"contentType": "text", "content": text}}).json()["id"]

    def send_mail(self, email, subject, text):
        self._call("POST", "/me/sendMail", {"message": {"subject": subject, "body": {"contentType": "Text", "content": text},
                                                        "toRecipients": [{"emailAddress": {"address": email}}]}})
        return "accepted"                            # sendMail returns 202 without a message ID
