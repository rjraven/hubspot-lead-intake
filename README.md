# AI Lead Intake to HubSpot

A small Python project I built to learn HubSpot CRM. It reads leads from a CSV file, saves them in HubSpot, and uses AI to score and summarise each message.

This is a personal learning project. It runs on a real HubSpot account with sample leads (no real customer data). I built it with help from an AI assistant (Claude), and I keep a [bug log](BUG-LOG.md) of the real problems.

## What it does

```mermaid
flowchart LR
    A[CSV with sample leads] --> B[Clean and check]
    B -->|bad email| C[Skip and log]
    B -->|good lead| D[Find or create Company]
    D --> E[Create or update Contact]
    E --> F[Create Deal if none exists]
    F --> G[AI: Hot, Warm or Cold<br/>+ 2-line summary]
    G --> H[Save score, summary and Note]
    H --> I[Log file]
```

- **Contacts** are matched by email, so the same person is not added twice.
- **Companies** are matched by the email domain.
- **Deals** start in the first stage of the default pipeline. Each contact gets one deal.
- **AI** saves its answer in two custom properties, `ai_lead_score` and `ai_summary`, and in a note.
- **Every run** is written to `logs/lead_intake.log`.

## Result of my real run (18 December 2026)

```
RUN END: 9 ok, 0 failed, 1 skipped in CSV
```

The CSV has 10 rows. One person appears twice and one email is wrong, both on purpose. HubSpot ended with 8 contacts, 7 companies and 8 deals from this project, with no duplicates.

## Set it up

You need Python 3.11 or newer, a free HubSpot account, and an [OpenRouter](https://openrouter.ai/keys) key.

**1. Create a HubSpot Service Key**

1. In HubSpot, go to **Development > Keys > Service keys**, or **Settings > Integrations > Service Keys**.
2. Click **Create service key** and give it a name.
3. Click **Add new scope** and tick:
   `crm.objects.contacts.read`, `crm.objects.contacts.write`,
   `crm.objects.companies.read`, `crm.objects.companies.write`,
   `crm.objects.deals.read`, `crm.objects.deals.write`
4. Click **Update**, then **Create**, and copy the key.

HubSpot stopped new legacy Private Apps in 2026. A Service Key is the replacement. It is sent the same way, as a Bearer token.

**2. Create two contact properties**

Go to **Settings > Properties > Contact properties > Create property**.

| Label | Internal name | Field type | Options |
|---|---|---|---|
| AI Lead Score | `ai_lead_score` | Dropdown select | Hot, Warm, Cold |
| AI Summary | `ai_summary` | Multi-line text | |

**3. Add your keys**

Copy `.env.example` to `.env` and put your real keys in `.env`. Git ignores this file.

## Run it

On Windows, double-click `run.bat`. Or run each step yourself:

```
pip install -r requirements.txt
python src/leads.py           # 1. read and check the CSV (no keys needed)
python src/check.py           # 2. test the HubSpot key and properties
python src/main.py            # 3. send the leads
python src/check.py --after   # 4. look for duplicates
```

## Tests

Double-click `run-tests.bat`. It has two parts:

1. **46 automated tests.** They use a mock API, which is a normal way to test without changing live data. They cover the CSV checks, duplicates, links, AI answers, rate limits and the log.
2. **A live check.** It connects to your real HubSpot account, tests the key and the properties, and looks for duplicates. It only reads.

To run only the automated tests:

```
pip install -r requirements-dev.txt
python -m pytest -v
```

The tests were also checked by breaking the code on purpose in 10 places. They caught all 10.

## Files

| File | Job |
|---|---|
| `src/leads.py` | Reads and cleans the CSV |
| `src/hubspot.py` | All HubSpot API calls |
| `src/ai.py` | AI score and summary, and checks the AI answer |
| `src/main.py` | Runs the full flow and writes the log |
| `src/check.py` | Tests the setup and looks for duplicates |
| `src/config.py` | Reads the keys from `.env` |
| `tests/` | Automated tests |

## Known limits

- A new message replaces the old AI score. In my run, one lead went from Hot to Warm after a small second message. Both notes are still on the contact.
- The company is saved before the contact. If HubSpot refuses the contact, the company stays there alone.
- It runs when I start it. It is not connected to a live web form.
- It uses HubSpot's v3 API, which worked in this project. HubSpot's newer API versions use dates in the address, such as `2026-03`.

## Screenshots

These are from my real HubSpot account, with sample data. The total of 10 contacts includes 2 sample contacts that HubSpot adds to new accounts.

**Contacts created by the script**

![Contacts list in HubSpot](docs/images/contacts.jpg)

**AI score and summary saved on a contact**

![AI Lead Score and AI Summary properties](docs/images/ai-properties.jpg)

**Two messages from one person: one contact, one deal, two notes**

![Contact with two AI notes, one company and one deal](docs/images/contact-notes.jpg)

**Deals in the first pipeline stage**

![Deals board in HubSpot](docs/images/deals.jpg)
