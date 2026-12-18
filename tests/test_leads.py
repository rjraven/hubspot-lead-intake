"""Step 1: reading and checking the CSV."""
import pytest

from leads import clean_lead, find_problem, load_leads


def test_email_is_trimmed_and_lowercase():
    assert clean_lead({"email": " MIA@Bakery.Example.com "})["email"] == "mia@bakery.example.com"


def test_domain_comes_from_email():
    assert clean_lead({"email": "mia@bakery.example.com"})["domain"] == "bakery.example.com"


@pytest.mark.parametrize("raw, clean", [
    ("+1 202 555 0101", "+12025550101"),
    ("(202) 555-0107", "2025550107"),
    ("", ""),
])
def test_phone_is_cleaned(raw, clean):
    assert clean_lead({"email": "a@b.com", "phone": raw})["phone"] == clean


@pytest.mark.parametrize("email", ["", "tess-at-wrongmail", "a@b", "two words@b.com", "a@@b.com"])
def test_bad_email_is_rejected(email):
    assert "bad email" in find_problem({"email": email, "message": "Hi"})


def test_empty_message_is_rejected():
    assert find_problem({"email": "a@b.com", "message": ""}) == "empty message"


def test_good_lead_has_no_problem():
    assert find_problem({"email": "a@b.com", "message": "Hi"}) is None


def test_sample_file():
    good, rejected = load_leads()
    assert len(good) == 9
    assert len({lead["email"] for lead in good}) == 8
    assert rejected == [(11, "bad email: tess-at-wrongmail")]


def test_sample_file_has_only_reserved_emails():
    good, _ = load_leads()
    assert all(lead["email"].endswith(".example.com") for lead in good)


def test_file_saved_by_excel(tmp_path):
    path = tmp_path / "leads.csv"
    path.write_text("first_name,email,message\nMia,mia@b.com,Hi\n", encoding="utf-8-sig")
    good, _ = load_leads(path)
    assert good[0]["first_name"] == "Mia"
