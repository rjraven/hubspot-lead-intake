"""Send every lead from the CSV to HubSpot, with an AI score and summary.

    python src/main.py
"""
import hashlib
import html
import logging

import requests

from ai import score_message
from config import LOG_FILE, get_key
from hubspot import HubSpot, HubSpotError
from leads import load_leads


def start_log():
    """Write messages to the screen and to the log file."""
    LOG_FILE.parent.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-7s %(message)s",
        handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"), logging.StreamHandler()],
    )


def process(lead, hubspot, ai_key, pipeline_id, stage_id):
    """Handle one lead. The note is saved last, so it means 'this lead is finished'."""
    text = lead["email"] + lead["message"]
    reference = "Ref " + hashlib.sha256(text.encode()).hexdigest()[:10]

    existing = hubspot.get_contact(lead["email"])
    if existing and hubspot.note_exists(existing["id"], reference):
        return "already done, skipped"

    company_id, company = hubspot.save_company(lead)
    contact_id, contact = hubspot.save_contact(lead)
    hubspot.link("contacts", contact_id, "companies", company_id)
    _, deal = hubspot.save_deal(lead, contact_id, company_id, pipeline_id, stage_id)

    score, summary = score_message(lead["message"], ai_key)
    hubspot.update_contact(contact_id, {"ai_lead_score": score, "ai_summary": summary})
    hubspot.add_note(contact_id, "<br>".join([
        f"<strong>AI score: {score}</strong>",
        html.escape(summary).replace("\n", "<br>"),
        f"Message: {html.escape(lead['message'])}",
        reference,
    ]))
    return f"contact {contact}, company {company}, deal {deal}, AI {score}"


def main():
    start_log()
    hubspot = HubSpot(get_key("HUBSPOT_TOKEN"))
    ai_key = get_key("OPENROUTER_API_KEY")
    leads, rejected = load_leads()
    logging.info("RUN START: %s leads to send", len(leads))
    pipeline_id, stage_id = hubspot.first_stage()

    failed = 0
    for line, reason in rejected:
        logging.warning("line %s skipped: %s", line, reason)
    for lead in leads:
        try:
            result = process(lead, hubspot, ai_key, pipeline_id, stage_id)
            logging.info("%s: %s", lead["email"], result)
        except (HubSpotError, RuntimeError, requests.RequestException) as error:
            failed += 1
            logging.error("%s: %s", lead["email"], error)
    logging.info("RUN END: %s ok, %s failed, %s skipped in CSV",
                 len(leads) - failed, failed, len(rejected))
    return 1 if failed else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (HubSpotError, requests.RequestException) as stop:
        logging.error("RUN STOPPED: %s", stop)
        raise SystemExit(1)
