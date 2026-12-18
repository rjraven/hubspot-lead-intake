# HubSpot study sheet

Parts marked **(used)** are in this project.

## The basics

- **CRM:** Customer Relationship Management. One place to keep customers, messages and sales.
- **Contact (used):** one person.
- **Company (used):** one business.
- **Deal (used):** one possible sale.
- **Ticket:** one customer problem or request for support.

## Main words

- **Property (used):** one field on a record, like Phone Number.
- **Internal name (used):** the name the API uses. The label is "AI Lead Score", the internal name is `ai_lead_score`.
- **Pipeline (used):** the steps a deal or ticket moves through.
- **Stage (used):** one step in the pipeline, like "Appointment Scheduled".
- **Association (used):** a link between two records, like a contact and a company.
- **List:** a group of records that match a rule, like "all Hot leads". HubSpot's menu now calls these **Segments**.
- **Form:** a web form that saves the answers in HubSpot.
- **Workflow:** automation inside HubSpot: "when this happens, do that". The full tool needs a Professional or Enterprise plan.
- **Sequence:** a set of timed one-to-one sales emails and tasks. It needs a paid plan.

## API basics

- **Service Key (used):** a secret key for one HubSpot account. It replaces new Private Apps.
- **Private App token:** the older way. Existing ones still work, so companies may still use them.
- **Bearer token (used):** how the key is sent: `Authorization: Bearer <key>`.
- **Scope (used):** what the key is allowed to do, like `crm.objects.contacts.write`.
- **Search (used):** find records by a property. New records can take a few seconds to appear.
- **Create (used):** `POST` adds a new record.
- **Update (used):** `PATCH` changes only the fields you send.
- **Batch call (used):** many records in one request. This project reads notes this way.
- **Rate limit:** on a free account, 100 requests per 10 seconds for each app and 250,000 per day for the account. Search has its own lower limit.

### Endpoints in this project

| Job | Call |
|---|---|
| Find a contact by email | `GET /crm/v3/objects/contacts/{email}?idProperty=email` |
| Create a contact, company, deal or note | `POST /crm/v3/objects/{type}` |
| Update a contact | `PATCH /crm/v3/objects/contacts/{id}` |
| Find a company by domain | `POST /crm/v3/objects/companies/search` |
| Read many notes | `POST /crm/v3/objects/notes/batch/read` |
| Get deal pipelines and stages | `GET /crm/v3/pipelines/deals` |
| Link two records | `PUT /crm/v4/objects/{type}/{id}/associations/default/{type}/{id}` |

### Common errors

| Code | Meaning |
|---|---|
| 400 | The data is wrong (this happened to me, see the bug log) |
| 401 | The key is wrong or missing |
| 403 | The key does not have the right scope |
| 404 | The record was not found |
| 429 | Too many requests. Wait, then try again |

## Interview questions

**How much HubSpot experience do you have?**
I'm a beginner. I built one personal project with the free CRM and the API. I have not used it at work yet.

**What did you build?**
A Python script that sends leads to HubSpot, links the contact, company and deal, and adds an AI score and summary.

**How do you stop duplicates?**
I look for the contact by email first. If it exists, I update it. For companies, I search by domain.

**What is the difference between a contact, a company and a deal?**
A contact is a person, a company is where they work, and a deal is a possible sale.

**What is an internal name?**
It's the name the API uses for a property. It can be different from the label on the screen.

**What do you do if you get a 403 error?**
I check the scopes on the key. A 403 usually means the key is not allowed to do that action.

**Have you used Workflows?**
Not in HubSpot yet, because the full tool needs a paid plan. I have built similar automation in n8n.

**How do you keep API keys safe?**
I keep them in a `.env` file that Git ignores. I never put them in code, logs or screenshots.

**Do you trust the AI score?**
Not fully. I check that the answer has the right format, but a person should still read important leads.

## Free HubSpot Academy courses

Take them in this order:

1. **Building Your Business With HubSpot Smart CRM**: the basics of using the CRM.
2. **[Integrating With HubSpot I: Foundations](https://academy.hubspot.com/courses/integrating-with-hubspot-foundations)** (certification, about 3 hours): APIs, keys and rate limits. The best fit for this project.
3. **[HubSpot Sales Hub Software](https://academy.hubspot.com/courses/hubspot-sales-hub-software)** (certification): deals and pipelines. Some lessons show paid features.
4. **[Data Integrations Certification](https://academy.hubspot.com/courses/data-integrations-certification-en)**: how data moves between HubSpot and other apps.
5. **Revenue Operations** (certification): how sales, marketing and service work together. Take this later.
