# Bug log

Only real problems from this project are here. All of them happened on 18 December 2026.

## 1. Private Apps were no longer available

- **What happened:** My plan used a HubSpot Private App token, but HubSpot no longer lets you create one.
- **Why it happened:** HubSpot stopped new legacy Private Apps in 2026. My plan was based on older guides.
- **How I fixed it:** I used a Service Key with six scopes. It is sent the same way, as a Bearer token.
- **What I learned:** Check the official docs and changelog before starting. Tools change quickly.

## 2. HubSpot refused every contact (400 INVALID_EMAIL)

- **What happened:** The first real run ended with `0 ok, 9 failed`. Each lead had this error:
  ```
  HubSpot 400: Property values were not valid: [{"isValid":false,
  "message":"Email address mia.sample@brightbakery.example is invalid",
  "error":"INVALID_EMAIL","name":"email"}]
  ```
- **Why it happened:** My sample emails ended in `.example`. This ending is reserved for examples, and HubSpot does not accept it.
- **How I fixed it:** I changed the emails to end in `.example.com`. It is also reserved for examples, so no real person uses it. The next run ended with `9 ok, 0 failed`.
- **What I learned:** My own email check was not the same as HubSpot's check. Automated tests are useful, but testing on the real HubSpot account showed this problem.

## 3. Seven companies were saved without contacts

- **What happened:** After bug 2, HubSpot had 7 companies but none of my contacts.
- **Why it happened:** The script saves the company first. Then the contact failed, so the company stayed there alone.
- **How I fixed it:** I updated the domain on those 7 companies with a small one-time script. The next run found them, so there were no duplicates.
- **What I learned:** When a job has many steps, it can stop in the middle. A second run must be safe.

## 4. A second message lowered a lead's score (not fixed yet)

- **What happened:** One lead was scored Hot. Her second message was small, and the score changed to Warm.
- **Why it happened:** The AI reads only the newest message, and the new score replaces the old one.
- **How I fixed it:** Not fixed yet. Both notes are still on the contact, so nothing is lost. Next, I would keep the higher score or send all messages to the AI.
- **What I learned:** "No errors" does not mean the result is right. I need to read the results too.
