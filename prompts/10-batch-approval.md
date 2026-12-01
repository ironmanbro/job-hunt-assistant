# 10. Batch approval: approve once, Claude submits and sends

The fastest mode. Claude prepares everything, you review **one batch file**, type **"Approve batch N"**, and Claude submits the applications and sends the HR emails in that batch without asking again.

## Step 1: Prepare the batch

Mark **Yes** in the Jobs tab and/or the HR Contacts tab first.

```text
Prepare a batch from my Yes rows (at most 10 jobs and 10 HR emails).
For each item: re-open the listing, run the scam check, tailor the resume
from profile.md, and write out the form answers and the exact email text.
Re-check each listing is still open. Save everything in reports/batch-[N].md, set Batch # and Status "In batch"
in the sheet, and show me a summary table. Submit and send nothing yet.
```

## Step 2: Review and approve

Open `reports/batch-[N].md`. It lists, for every item:
- the job link, the resume file and every form answer
- the HR email address, where it was found, the subject, the **exact body** and the attachment

To remove an item, say "Remove item 3 from batch N". When it all looks right, type:

```text
Approve batch [N]
```

## Step 3: Claude runs it

```text
Run approved batch [N] exactly as written in reports/batch-[N].md.
```

Claude:
- submits each application and sends each email **exactly as approved**
- **does not change** any text, recipient or attachment. If anything differs from the batch file, it skips that item
- marks an item **Needs you** and moves on if it hits a login, CAPTCHA, OTP, unexpected question, assessment or red flag
- logs the date, the status and the sent-text file in the sheet
- finishes with a report of what was sent, what was submitted and what needs you

## Built-in limits (in CLAUDE.md)
- At most **10 applications and 10 emails per day**
- Only **published** hiring emails. No guessed addresses
- Only **one email per HR contact** every 7 days
- An approval covers **only that batch**. It never covers future jobs or emails

> [!NOTE]
> Depending on your Claude app and permission settings, Claude may still show a confirmation before some sends or submits. Some job sites also block automated submission. In those cases click the button yourself. The batch file tells you exactly what to submit.
