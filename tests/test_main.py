"""The full flow, from CSV to HubSpot, tested with the mock API."""
import logging

import pytest

import main
from config import get_key
from hubspot import HubSpot, HubSpotError


def run(lead):
    return main.process(lead, HubSpot("t"), "key", "default", "first")


@pytest.fixture
def log_file(tmp_path, monkeypatch):
    """Let main() write a real log file, but in a temporary folder."""
    path = tmp_path / "logs" / "test.log"
    monkeypatch.setattr(main, "LOG_FILE", path)
    start_log = main.start_log

    def start_clean_log():
        # pytest adds its own handlers, and they would block our log file
        monkeypatch.setattr(logging.root, "handlers", [])
        start_log()

    monkeypatch.setattr(main, "start_log", start_clean_log)
    yield path
    for handler in logging.root.handlers:
        handler.close()


def test_one_lead_fills_everything(api, lead):
    assert run(lead) == "contact created, company created, deal created, AI Hot"
    contact = api.contact(lead["email"])
    assert contact["ai_lead_score"] == "Hot"
    assert contact["ai_summary"] == "Wants it soon\nCall today"
    deal = next(iter(api.records["deals"].values()))["properties"]
    assert (deal["pipeline"], deal["dealstage"]) == ("default", "first")


def test_records_are_linked(api, lead):
    run(lead)
    pairs = {(link[0], link[2]) for link in api.links}
    assert {("contacts", "companies"), ("deals", "contacts"),
            ("deals", "companies"), ("notes", "contacts")} <= pairs


def test_same_lead_twice_is_skipped(api, lead):
    run(lead)
    assert run(lead) == "already done, skipped"
    assert [api.count(t) for t in ("contacts", "companies", "deals", "notes")] == [1, 1, 1, 1]


def test_second_message_adds_a_note_but_no_new_contact_or_deal(api, lead):
    run(lead)
    run({**lead, "message": "One more thing."})
    assert [api.count(t) for t in ("contacts", "companies", "deals", "notes")] == [1, 1, 1, 2]


def test_lead_is_kept_when_ai_fails_and_finished_next_time(api, lead):
    api.ai_answers = ["not json"] * 3
    with pytest.raises(RuntimeError):
        run(lead)
    assert [api.count(t) for t in ("contacts", "deals", "notes")] == [1, 1, 0]
    assert run(lead) == "contact updated, company found, deal found, AI Hot"
    assert [api.count(t) for t in ("contacts", "deals", "notes")] == [1, 1, 1]


def test_message_cannot_add_html_to_the_note(api, lead):
    run({**lead, "message": "<script>alert(1)</script>"})
    body = next(iter(api.records["notes"].values()))["properties"]["hs_note_body"]
    assert "<script>" not in body and "&lt;script&gt;" in body


def test_email_refused_by_hubspot(lead):
    """BUG-LOG.md, bug 2: HubSpot does not accept emails that end in .example."""
    with pytest.raises(HubSpotError, match="INVALID_EMAIL"):
        run({**lead, "email": "mia@bakery.example"})


def test_full_run_with_the_sample_file(api, log_file):
    assert main.main() == 0
    assert [api.count(t) for t in ("contacts", "companies", "deals", "notes")] == [8, 7, 8, 9]
    log = log_file.read_text(encoding="utf-8")
    assert "RUN END: 9 ok, 0 failed, 1 skipped in CSV" in log
    assert "test-token" not in log and "test-key" not in log


def test_one_bad_lead_does_not_stop_the_others(api, log_file):
    api.ai_answers = ["not json"] * 3
    assert main.main() == 1
    assert "RUN END: 8 ok, 1 failed" in log_file.read_text(encoding="utf-8")


@pytest.mark.parametrize("value", ["", "your-service-key-replace-me"])
def test_missing_key_stops_with_a_clear_message(monkeypatch, value):
    monkeypatch.setenv("HUBSPOT_TOKEN", value)
    with pytest.raises(SystemExit, match="HUBSPOT_TOKEN is missing"):
        get_key("HUBSPOT_TOKEN")
