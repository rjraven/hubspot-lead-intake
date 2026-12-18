"""Step 1: read the leads from a CSV file, clean them and check them.

This step does not use HubSpot or AI, so you can test it with no keys:
    python src/leads.py
"""
import csv
import re
from pathlib import Path

DEFAULT_CSV = Path(__file__).resolve().parent.parent / "data" / "sample_leads.csv"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def clean_lead(row):
    """Trim spaces, lowercase the email and get the company domain from it."""
    lead = {key: (value or "").strip() for key, value in row.items() if key}
    lead["email"] = lead.get("email", "").lower()
    # Keep only digits and a leading +, for example "+1 202 555 0101" -> "+12025550101"
    phone = lead.get("phone", "")
    digits = re.sub(r"\D", "", phone)
    lead["phone"] = ("+" if phone.startswith("+") else "") + digits
    lead["domain"] = lead["email"].split("@")[-1] if "@" in lead["email"] else ""
    return lead


def find_problem(lead):
    """Return a short reason if the lead cannot be used, or None if it is OK."""
    if not EMAIL_PATTERN.match(lead["email"]):
        return f"bad email: {lead['email'] or '(empty)'}"
    if not lead.get("message"):
        return "empty message"
    return None


def load_leads(path=DEFAULT_CSV):
    """Return two lists: good leads, and (line number, reason) for rejected ones."""
    good, rejected = [], []
    # utf-8-sig also reads CSV files saved by Excel
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            lead = clean_lead(row)
            problem = find_problem(lead)
            if problem:
                rejected.append((reader.line_num, problem))
            else:
                good.append(lead)
    return good, rejected


if __name__ == "__main__":
    leads, bad = load_leads()
    for lead in leads:
        print(f"OK    {lead['email']:<42} {lead['phone']:<14} {lead['domain']}")
    for line, reason in bad:
        print(f"SKIP  line {line}: {reason}")
    unique = len({lead["email"] for lead in leads})
    print(f"\n{len(leads)} good leads ({unique} different emails), {len(bad)} skipped")
