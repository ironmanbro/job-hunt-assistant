# 8. Process my "Yes" jobs (prepare-only)

First mark **Yes** or **No** in the `Apply? (Yes/No)` column of the **Jobs** tab. If you use Google Sheets, make sure Claude can open the sheet in your Chrome profile, or download it as `.xlsx` into this folder.

```text
Read the Jobs tab of my job-hunt sheet. List every row where Apply = Yes
and Status is Fit assessed or Approved, and show me that list before you start.
Then, one job at a time:
1. Re-open the listing. If it has closed or changed, tell me and skip it.
2. Tailor a resume in CV/ using only facts from profile.md. List the facts used.
3. Fill the application where the site allows, using screening_answers.md.
4. STOP before the final submit. Show me every answer and the attached file.
   Wait for me to say I have submitted.
5. Only after I confirm, set Status to Submitted, then fill Resume used, Date applied and
   Follow-up date (+7 days).
Set rows where Apply = No to Skipped.
If you see a CAPTCHA, a sign-in prompt or an "unusual activity" warning, stop.
```
