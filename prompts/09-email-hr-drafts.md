# 9. Draft emails to my "Yes" HR contacts (prepare-only)

First mark **Yes** in the `Email them? (Yes/No)` column of the **HR Contacts** tab. For Gmail drafts, set `"allow_gmail": true` in `config.json` and sign in yourself in the Chrome profile Claude uses. Without it, Claude saves the drafts as files for you to copy.

```text
Read the HR Contacts tab. List every row where Email them = Yes and
Draft status is Not started, with the linked job, and show me that list.
For each one:
1. Check the "Where it was found" link still shows this email for this
   company. If not, mark it and skip it.
2. Use the tailored resume for that job (make one from profile.md if missing).
3. Write a short email (under 120 words): the role, 2-3 matching facts from
   profile.md and a polite ask. Include no invented facts.
4. Show me the text. After I approve it, save it as a Gmail DRAFT with the
   resume attached. Do NOT send it.
5. Set Draft status to Draft saved and Resume attached.
I will send each draft myself and mark it Sent by user.
```

## Follow-ups

```text
List HR contacts marked Sent by user, with no reply, where the follow-up
date has passed. Draft a short, polite follow-up for each as a Gmail draft.
Send nothing.
```
