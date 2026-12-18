"""The HubSpot calls, tested with the mock API."""
import pytest

from mock_api import Reply
from hubspot import HubSpot, HubSpotError


def test_new_contact_is_created_then_updated(api, lead):
    hubspot = HubSpot("t")
    first_id, first = hubspot.save_contact(lead)
    second_id, second = hubspot.save_contact({**lead, "phone": "+19999"})
    assert (first, second) == ("created", "updated")
    assert first_id == second_id
    assert api.count("contacts") == 1
    assert api.contact(lead["email"])["phone"] == "+19999"


def test_company_is_found_by_domain(api, lead):
    _, first = HubSpot("t").save_company(lead)
    _, second = HubSpot("t").save_company(lead)
    assert (first, second) == ("created", "found")
    assert api.count("companies") == 1


def test_company_is_not_doubled_when_search_is_slow(api, lead, monkeypatch):
    hubspot = HubSpot("t")
    monkeypatch.setattr(hubspot, "search", lambda *args: [])
    hubspot.save_company(lead)
    hubspot.save_company(lead)
    assert api.count("companies") == 1


def test_contact_gets_only_one_deal(api, lead):
    hubspot = HubSpot("t")
    contact_id, _ = hubspot.save_contact(lead)
    company_id, _ = hubspot.save_company(lead)
    assert hubspot.save_deal(lead, contact_id, company_id, "default", "first")[1] == "created"
    assert hubspot.save_deal(lead, contact_id, company_id, "default", "first")[1] == "found"
    assert api.count("deals") == 1


def test_first_stage_uses_the_display_order(api):
    assert HubSpot("t").first_stage() == ("default", "first")


def test_waits_and_tries_again_after_429(api, lead):
    api.forced = [Reply(429), Reply(429)]
    assert HubSpot("t").first_stage() == ("default", "first")
    assert len(api.calls) == 3


def test_gives_up_after_four_429s(api):
    api.forced = [Reply(429)] * 10
    with pytest.raises(HubSpotError, match="429"):
        HubSpot("t").first_stage()
    assert len(api.calls) == 4


def test_missing_scope_is_a_clear_error(api):
    api.forced = [Reply(403, {"message": "missing scopes"})]
    with pytest.raises(HubSpotError, match="HubSpot 403: missing scopes"):
        HubSpot("t").first_stage()
