"""All calls to the HubSpot API are in this file."""
import time

import requests

BASE_URL = "https://api.hubapi.com"


class HubSpotError(Exception):
    """HubSpot refused a request."""

    def __init__(self, status, message):
        super().__init__(f"HubSpot {status}: {message}")
        self.status = status


class HubSpot:
    def __init__(self, token):
        self.session = requests.Session()
        self.session.headers["Authorization"] = f"Bearer {token}"
        # Search can be a few seconds behind, so remember companies from this run
        self.company_ids = {}

    def call(self, method, path, **kwargs):
        """Send one request. If we hit the rate limit (429), wait and try again."""
        for attempt in range(4):
            response = self.session.request(method, BASE_URL + path, timeout=30, **kwargs)
            if response.status_code == 429 and attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            break
        if not response.ok:
            try:
                message = response.json().get("message", "")
            except ValueError:
                message = response.text
            raise HubSpotError(response.status_code, message[:300])
        return response.json() if response.content else {}

    def search(self, object_type, name, value, properties):
        """Find records where one property is equal to a value."""
        body = {
            "filterGroups": [{"filters": [
                {"propertyName": name, "operator": "EQ", "value": value}]}],
            "properties": properties,
            "limit": 100,
        }
        return self.call("POST", f"/crm/v3/objects/{object_type}/search", json=body)["results"]

    def get_contact(self, email):
        """Look up a contact by email. Return None if there is no such contact."""
        try:
            return self.call("GET", f"/crm/v3/objects/contacts/{email}",
                             params={"idProperty": "email"})
        except HubSpotError as error:
            if error.status == 404:
                return None
            raise

    def save_contact(self, lead):
        """Create the contact, or update it if the email is already in HubSpot."""
        properties = {
            "email": lead["email"],
            "firstname": lead["first_name"],
            "lastname": lead["last_name"],
            "phone": lead["phone"],
            "company": lead["company"],
        }
        existing = self.get_contact(lead["email"])
        if existing:
            self.update_contact(existing["id"], properties)
            return existing["id"], "updated"
        created = self.call("POST", "/crm/v3/objects/contacts", json={"properties": properties})
        return created["id"], "created"

    def update_contact(self, contact_id, properties):
        self.call("PATCH", f"/crm/v3/objects/contacts/{contact_id}",
                  json={"properties": properties})

    def save_company(self, lead):
        """Find the company by its domain, or create it."""
        domain = lead["domain"]
        if domain in self.company_ids:
            return self.company_ids[domain], "found"
        found = self.search("companies", "domain", domain, ["domain"])
        if found:
            company_id, result = found[0]["id"], "found"
        else:
            created = self.call("POST", "/crm/v3/objects/companies",
                                json={"properties": {"name": lead["company"], "domain": domain}})
            company_id, result = created["id"], "created"
        self.company_ids[domain] = company_id
        return company_id, result

    def link(self, from_type, from_id, to_type, to_id):
        """Associate two records. Doing it twice is safe."""
        self.call("PUT", f"/crm/v4/objects/{from_type}/{from_id}"
                         f"/associations/default/{to_type}/{to_id}")

    def linked_ids(self, from_type, from_id, to_type):
        path = f"/crm/v4/objects/{from_type}/{from_id}/associations/{to_type}"
        results = self.call("GET", path, params={"limit": 500})["results"]
        return [str(item["toObjectId"]) for item in results]

    def first_stage(self):
        """Return (pipeline id, id of its first stage) for the default deal pipeline."""
        pipelines = self.call("GET", "/crm/v3/pipelines/deals")["results"]
        pipeline = next((p for p in pipelines if p["id"] == "default"), pipelines[0])
        stage = min(pipeline["stages"], key=lambda s: s["displayOrder"])
        return pipeline["id"], stage["id"]

    def save_deal(self, lead, contact_id, company_id, pipeline_id, stage_id):
        """Create one deal per contact, so a second message does not add another."""
        existing = self.linked_ids("contacts", contact_id, "deals")
        if existing:
            return existing[0], "found"
        name = f"{lead['company']} - {lead['first_name']} {lead['last_name']}"
        deal = self.call("POST", "/crm/v3/objects/deals", json={"properties": {
            "dealname": name, "pipeline": pipeline_id, "dealstage": stage_id}})
        self.link("deals", deal["id"], "contacts", contact_id)
        self.link("deals", deal["id"], "companies", company_id)
        return deal["id"], "created"

    def note_exists(self, contact_id, reference):
        """Check if a note with this reference is already on the contact."""
        ids = self.linked_ids("contacts", contact_id, "notes")
        if not ids:
            return False
        notes = self.call("POST", "/crm/v3/objects/notes/batch/read", json={
            "properties": ["hs_note_body"], "inputs": [{"id": i} for i in ids[:100]]})
        return any(reference in (n["properties"].get("hs_note_body") or "")
                   for n in notes["results"])

    def add_note(self, contact_id, body):
        note = self.call("POST", "/crm/v3/objects/notes", json={"properties": {
            "hs_note_body": body, "hs_timestamp": str(int(time.time() * 1000))}})
        self.link("notes", note["id"], "contacts", contact_id)
