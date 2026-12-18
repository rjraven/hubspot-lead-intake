"""Look in HubSpot without changing anything.

    python src/check.py          test the key and the custom properties
    python src/check.py --after  count what is in HubSpot and look for duplicates
"""
import sys

import requests

from config import get_key
from hubspot import HubSpot, HubSpotError
from leads import load_leads


def check_before(hubspot):
    pipeline_id, stage_id = hubspot.first_stage()
    print(f"OK    key works. Deals will start in stage '{stage_id}' of '{pipeline_id}'")
    for object_type in ("contacts", "companies"):
        hubspot.call("GET", f"/crm/v3/objects/{object_type}", params={"limit": 1})
        print(f"OK    can read {object_type}")
    for name in ("ai_lead_score", "ai_summary"):
        hubspot.call("GET", f"/crm/v3/properties/contacts/{name}")
        print(f"OK    property {name} exists")


def check_after(hubspot):
    leads, _ = load_leads()
    problems = 0
    for email in sorted({lead["email"] for lead in leads}):
        found = hubspot.search("contacts", "email", email, ["ai_lead_score"])
        deals = hubspot.linked_ids("contacts", found[0]["id"], "deals") if found else []
        score = found[0]["properties"].get("ai_lead_score") if found else None
        good = len(found) == 1 and len(deals) == 1 and score
        problems += not good
        print(f"{'OK   ' if good else 'CHECK'} {email:<42} "
              f"contacts={len(found)} deals={len(deals)} score={score}")
    for domain in sorted({lead["domain"] for lead in leads}):
        count = len(hubspot.search("companies", "domain", domain, ["domain"]))
        problems += count != 1
        print(f"{'OK   ' if count == 1 else 'CHECK'} {domain:<42} companies={count}")
    print(f"\n{problems} problems found")
    return 1 if problems else 0


if __name__ == "__main__":
    try:
        client = HubSpot(get_key("HUBSPOT_TOKEN"))
        raise SystemExit(check_after(client) if "--after" in sys.argv else check_before(client))
    except (HubSpotError, requests.RequestException) as error:
        print(f"ERROR {error}")
        raise SystemExit(1)
