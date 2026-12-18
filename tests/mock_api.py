"""Mock API for the automated tests. It answers like HubSpot and the AI, so the
tests run without keys and never change the real HubSpot account."""
import itertools
import json
import re


class Reply:
    """Looks like a response from the requests library."""

    def __init__(self, status, body=None):
        self.status_code = status
        self.ok = status < 400
        self.body = body or {}
        self.content = b"x"
        self.text = ""

    def json(self):
        return self.body

    def raise_for_status(self):
        if not self.ok:
            raise ValueError(f"HTTP {self.status_code}")


class MockApi:
    def __init__(self):
        self.records = {"contacts": {}, "companies": {}, "deals": {}, "notes": {}}
        self.links = set()
        self.ids = itertools.count(101)
        self.calls = []
        self.forced = []      # replies to send first, for example a 429
        self.ai_answers = []  # AI texts to send first; after that, the default
        self.default_ai = json.dumps({"score": "Hot", "summary": ["Wants it soon", "Call today"]})

    def count(self, object_type):
        return len(self.records[object_type])

    def contact(self, email):
        return next(r["properties"] for r in self.records["contacts"].values()
                    if r["properties"]["email"] == email)

    def request(self, session, method, url, **kwargs):
        """Takes the place of requests.Session.request."""
        self.calls.append((method, url))
        if "openrouter.ai" in url:
            text = self.ai_answers.pop(0) if self.ai_answers else self.default_ai
            return Reply(200, {"choices": [{"message": {"content": text}}]})
        if self.forced:
            return self.forced.pop(0)
        path = url.removeprefix("https://api.hubapi.com")
        return self.hubspot(method, path, kwargs.get("json") or {})

    def hubspot(self, method, path, body):
        if path == "/crm/v3/pipelines/deals":
            # The first stage is not first in the list, on purpose
            return Reply(200, {"results": [{"id": "default", "stages": [
                {"id": "second", "displayOrder": 1}, {"id": "first", "displayOrder": 0}]}]})

        link = re.fullmatch(r"/crm/v4/objects/(\w+)/(\w+)/associations/default/(\w+)/(\w+)", path)
        if link:
            a, a_id, b, b_id = link.groups()
            self.links |= {(a, a_id, b, b_id), (b, b_id, a, a_id)}
            return Reply(200)
        linked = re.fullmatch(r"/crm/v4/objects/(\w+)/(\w+)/associations/(\w+)", path)
        if linked:
            return Reply(200, {"results": [
                {"toObjectId": int(x[3])} for x in self.links if x[:3] == linked.groups()]})

        object_type, *rest = path.removeprefix("/crm/v3/objects/").split("/")
        table = self.records[object_type]
        if rest == ["search"]:
            rule = body["filterGroups"][0]["filters"][0]
            return Reply(200, {"results": [
                r for r in table.values()
                if r["properties"].get(rule["propertyName"]) == rule["value"]]})
        if rest == ["batch", "read"]:
            return Reply(200, {"results": [table[i["id"]] for i in body["inputs"]]})
        if method == "POST":
            # The real HubSpot refuses emails that end in .example (BUG-LOG.md, bug 2)
            if body["properties"].get("email", "").endswith(".example"):
                return Reply(400, {"message": "INVALID_EMAIL"})
            new_id = str(next(self.ids))
            table[new_id] = {"id": new_id, "properties": dict(body["properties"])}
            return Reply(201, table[new_id])
        if method == "PATCH":
            table[rest[0]]["properties"].update(body["properties"])
            return Reply(200, table[rest[0]])
        for record in table.values():
            if record["properties"].get("email") == rest[0]:
                return Reply(200, record)
        return Reply(404, {"message": "not found"})
