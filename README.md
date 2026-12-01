<div align="center">

<img src="assets/banner.svg" alt="Job-Hunt Assistant for Claude Code" width="100%">

<br>

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Built for Claude Code](https://img.shields.io/badge/Built%20for-Claude%20Code-D97757)](https://claude.com/claude-code)
[![Cost: Free](https://img.shields.io/badge/Extra%20cost-%E2%82%B90-brightgreen)](#-what-you-need)
[![No code needed](https://img.shields.io/badge/Coding-not%20needed-blue)](#-get-started-in-3-minutes)
[![Made for India](https://img.shields.io/badge/Made%20for-India%20%F0%9F%87%AE%F0%9F%87%B3-orange)](#-built-for-indian-job-seekers)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-purple.svg)](CONTRIBUTING.md)

### Stop job-hunting in 20 browser tabs.
**Claude finds the jobs, scores them, tailors your resume and prepares your applications and HR emails.<br>You review, then click Submit and Send.**

[**🚀 Get started**](#-get-started-in-3-minutes) · [**👀 See an example**](examples/priya/) · [**🛡️ Scam checklist**](docs/scam-checklist.md) · [**❓ FAQ**](#-faq)

</div>

---

## ✨ Why this exists

Job hunting is a second full-time job. You search five portals, read 50 listings, rewrite your resume each time, lose track of what you applied to, forget to follow up, and dodge fake recruiters.

**This kit hands the boring parts to Claude and keeps every decision with you.**

<table>
<tr>
<td width="50%" valign="top">

### ❌ Without it
- One generic resume for every job
- A messy spreadsheet (or none at all)
- "Did I already apply here?"
- Missed follow-ups
- Falling for "pay ₹1,999 to register" scams

</td>
<td width="50%" valign="top">

### ✅ With it
- A **tailored resume** for every job, using only true facts
- One **Yes/No sheet** that tracks everything
- **Duplicate detection** built in
- A **list of follow-ups due**, 7 days after you apply
- Every job **scam-checked** automatically

</td>
</tr>
</table>

---

## 🎯 What it does

| | Feature | What you get |
|:-:|---|---|
| 🔍 | **Smart job matching** | A fit score out of 100, with the reasons: *"You have 4 of 5 required skills. Gap: they want 3 years, you have 2."* |
| 📄 | **Resume truth engine** | Every tailored resume traces back to your verified master profile. **Nothing is ever invented.** |
| ✅ | **Yes/No sheet** | Excel or Google Sheets. Pick **Yes** and Claude prepares the application. |
| ✉️ | **HR email drafts** | It uses only *published* hiring emails, with the source link as proof, and saves a Gmail **draft** with your resume attached. |
| 🛡️ | **Scam filter** | Checks every job against 10 red flags, such as fees, WhatsApp-only "HR" and requests for Aadhaar or PAN. |
| 🎤 | **Interview coach** | Builds questions from the real job description, quizzes you and gives feedback on your answers. |
| 📊 | **Weekly report** | Applied, replies, interviews, response rate and what to improve next week. |
| ⚡ | **Execution mode** *(optional, off by default)* | Switch it on yourself, approve a batch file, and Claude may submit and send those exact items where the site allows |
| 🧭 | **Application insights** | Responses and interviews by role, company, source and resume version, recurring skill gaps and pay comparison, with sample sizes |
| 🔒 | **Privacy tools** | Scan for sensitive data, export or delete your files ([data flow](docs/privacy.md)) |
| 🏢 | **Company-first discovery** | Checks your target employers' Greenhouse, Lever and Ashby boards, removes duplicates and flags expired jobs ([limits](prompts/11-company-discovery.md)) |
| 🧪 | **Resume compatibility check** | Layout risks, job-description terms, genuine gaps, unverified numbers and a record of which version went where. **Not an ATS score** |
| ⏰ | **Daily search** *(optional)* | A morning scheduled task that adds up to 10 fresh matches to your sheet. |

---

## 🔄 How it works

```mermaid
flowchart LR
    A[📄 Your resume] --> B[🧠 Master profile<br/>verified facts only]
    B --> C[🔍 Claude finds jobs<br/>+ fit score + scam check]
    C --> D{✅ You pick<br/>Yes / No}
    D -- Yes --> E[📄 Tailored resume<br/>+ form answers + email text]
    E --> F[👆 YOU click Submit / Send]
    E -. optional execution mode<br/>+ approved batch .-> G[⚡ Claude submits / sends<br/>where the site allows]
    G -- CAPTCHA / login / surprise --> H[🙋 Needs you]
    D -- No --> I[🗑️ Skipped]
    F --> J[📊 Tracker + insights]
    G --> J
```

> **The golden rule:** the kit is **prepare-only by default**. Claude prepares; you click Submit and Send.

---

## 🚀 Get started in 3 minutes

**1. Get your copy.** Click the green **`Use this template`** button above, then **Create a new repository** and set it to **🔒 Private**. Or click **Code → Download ZIP**.

**2. Add your resume.** Drop your `.docx` or `.pdf` into `CV/versions/`.

**3. Open the folder in [Claude Code](https://claude.com/claude-code)** (the desktop app's Code tab, or the terminal) and paste:

```text
Read README.md and CLAUDE.md. Guide me through setup step by step.
Do one step at a time. Tell me what I must do myself, do what you can,
check it worked, and wait for me before the next step.
```

That's it. Claude interviews you about roles, cities, CTC and notice period, builds your profile, and you're ready to search.

> [!IMPORTANT]
> Keep your copy **private**. It will contain your phone number, salary and marks.

---

## 🗂️ The Yes/No sheet

Your whole job hunt lives in one file: [`templates/job-hunt-sheet.xlsx`](templates/job-hunt-sheet.xlsx).

**📋 Jobs tab**

| # | Company | Role | Fit | Why it fits / gaps | Red flags | **Apply?** | Status |
|:-:|---|---|:-:|---|---|:-:|---|
| 1 | Finlytics | Data Analyst | **81** | SQL ✅ Power BI ✅ Fintech ❌ | None | ✅ **Yes** | Submitted |
| 2 | QuickHire | "WFH Analyst" | — | — | 🚩 Fee, WhatsApp-only HR | ❌ **No** | Skipped |

**👤 HR Contacts tab**

| Company | Email | Found at | **Email them?** | Draft status |
|---|---|---|:-:|---|
| Finlytics | talent@finlytics.example | careers page ↗ | ✅ **Yes** | Draft saved |

*(The rows above are fictional sample data.)*

Then choose your speed:

| Mode | You say | What happens |
|---|---|---|
| 🛡️ **Prepare-only** (default) | "Process my Yes jobs" ([08](prompts/08-process-yes-jobs.md)) / "Draft emails for my Yes HR contacts" ([09](prompts/09-email-hr-drafts.md)) | Claude prepares each one, and you click Submit or Send yourself |
| ⚡ **Execution** (you switch it on) | "Prepare a batch", then "Approve batch 3" ([10](prompts/10-batch-approval.md)) | Claude may submit and send exactly that batch, within daily caps. **Never past a CAPTCHA, login or other site security** |

---

## 📚 Ready-made prompts

| # | Prompt | When to use it |
|:-:|---|---|
| 01 | [Setup](prompts/01-setup.md) | First time only |
| 02 | [Find jobs](prompts/02-find-jobs.md) | Whenever you want fresh matches |
| 03 | [Tailor & apply](prompts/03-tailor-apply.md) | Apply to specific jobs by number |
| 04 | [Recruiter outreach](prompts/04-outreach.md) | One-off email to a recruiter |
| 05 | [Interview prep](prompts/05-interview-prep.md) | When you get an interview 🎉 |
| 06 | [Weekly report](prompts/06-weekly-report.md) | Every Sunday |
| 07 | [Daily search](prompts/07-daily-search.md) | Automate the morning search |
| 08 | [Process Yes jobs](prompts/08-process-yes-jobs.md) | After you mark jobs Yes |
| 09 | [Email Yes HR contacts](prompts/09-email-hr-drafts.md) | After you mark HR contacts Yes |
| 10 | [Execution mode](prompts/10-batch-approval.md) | Optional. Only after you switch it on |
| 11 | [Company-first discovery](prompts/11-company-discovery.md) | Check target employers directly |
| 12 | [Resume intelligence](prompts/12-resume-check.md) | Before you submit a tailored resume |

> Prompts 11 and 12 use two small Python scripts in `tools/` (Python 3.10+, free). The rest of the kit works without Python. Run the tests with `python -m unittest discover -s tests`.

---

## 🇮🇳 Built for Indian job seekers

- **CTC-aware:** fixed and variable pay, expected CTC, in-hand pay.
- **Notice-period ready:** notice days, buyout, serving notice, last working day.
- **Naukri-style screening answers** filled in once and reused everywhere.
- **Scam filter** tuned to common Indian job frauds, with reporting via **cybercrime.gov.in** or helpline **1930**.

It works anywhere in the world too. Just ignore the India-only fields.

---

## 👀 See it in action

The [`examples/priya/`](examples/priya/) folder follows **Priya**, a fictional data analyst from Pune, through the whole process:

- 🧠 [Her verified profile](examples/priya/profile.md)
- 🎯 [A job scored 81/100](examples/priya/jobs/001-finlytics-data-analyst.md), with the full breakdown
- 🚩 [A scam job caught and skipped](examples/priya/jobs/002-quickhire-data-analyst.md)
- 📄 [Her tailored resume](examples/priya/CV/data-analyst-finlytics.md), listing exactly which facts were used
- ✉️ [An HR email draft](examples/priya/hr-email-draft-finlytics.md) waiting for her approval

---

## 📊 Track and learn

`Discovered → Verified → Fit assessed → Approved → Resume tailored → Submitted → Recruiter contacted → Interview scheduled → Interview completed → Offer / Rejected / Withdrawn`

The sheet holds jobs, a recruiter contact list, interview rounds and an activity history. `python tools/insights.py` summarises what's getting responses and lists upcoming interviews and due follow-ups. Try it on fictional data:

```text
python tools/insights.py examples/sample-data/job-hunt-sheet.xlsx
```

It reports counts with sample sizes. Small groups get no rate, and a pattern doesn't prove a cause.

**Help:** [Troubleshooting](docs/troubleshooting.md) · [Privacy and data flow](docs/privacy.md) · [Changelog](CHANGELOG.md) · `python tools/doctor.py`

---

## 🛡️ Safety first: what Claude will never do

<table>
<tr><td>🔑</td><td>Ask for, type or store <b>passwords, OTPs or CAPTCHAs</b></td></tr>
<tr><td>👤</td><td>Create accounts in your name</td></tr>
<tr><td>🤥</td><td><b>Invent</b> skills, numbers, dates or grades</td></tr>
<tr><td>📝</td><td>Take tests or assessments for you</td></tr>
<tr><td>📤</td><td><b>Submit or send anything by default</b>. That needs execution mode, switched on by you, plus an approved batch</td></tr>
<tr><td>🧱</td><td>Get past a <b>CAPTCHA, login or any site security control</b>, even with an approval</td></tr>
<tr><td>🚦</td><td>Go over <b>10 applications or 10 emails a day</b>, or email the same HR twice in a week</td></tr>
<tr><td>🕵️</td><td>Guess email addresses or scrape private data</td></tr>
<tr><td>💸</td><td>Use paid tools, credits or subscriptions</td></tr>
</table>

All the rules live in [`CLAUDE.md`](CLAUDE.md). Read them, and change them if you like.

---

## 🧰 What you need

| Required | Optional |
|---|---|
| ✅ [Claude Code](https://claude.com/claude-code) on an eligible Claude plan | 🌐 Chrome + the Claude in Chrome extension (for browser tasks) |
| ✅ Your resume | 📊 Google Sheets (to use the sheet online) |
| ✅ Your LinkedIn link | 📧 Gmail (for HR email drafts) |
| | 🐍 Python 3.10+ (for discovery and resume checks) |

**No paid scrapers, email finders or auto-apply bots.** Every run uses your Claude plan's normal usage limits.

---

## ❓ FAQ

<details>
<summary><b>Can it apply to jobs and email HR automatically?</b></summary>
<br>
<b>Not by default.</b> There's an optional <a href="prompts/10-batch-approval.md">execution mode</a>: you set <code>"execution_mode": true</code> yourself, review a batch file and type <i>"Approve batch N"</i>. Claude may then submit and send exactly those items where the site allows it. It never gets past a CAPTCHA, login or other security control. Many sites restrict automation, your Claude app may still ask you to confirm, and these limits are instructions, not a technical lock. This mode hasn't been tested end to end on real job sites.
</details>

<details>
<summary><b>Can it find any HR's email address?</b></summary>
<br>
Only emails that are <i>published</i>, for example on a careers page or in a job post. It never guesses addresses like a first name plus the company domain, and it saves the source link for every email. Often there's no public email, so apply through the portal.
</details>

<details>
<summary><b>Is it safe to use on LinkedIn or Naukri?</b></summary>
<br>
LinkedIn's rules prohibit automated use, and other portals may restrict it too. Browser help, even slow and approved, can get an account limited. The safest way is to browse yourself and paste links to Claude. Public company career pages are lower risk. Read each site's terms.
</details>

<details>
<summary><b>Will it make up achievements to make my resume look better?</b></summary>
<br>
Never. Every line traces back to <code>profile.md</code>, which holds facts you've confirmed. If something is missing, Claude asks you.
</details>

<details>
<summary><b>Does it cost anything?</b></summary>
<br>
The kit is free (MIT). You need a Claude plan that includes Claude Code. Browser tasks and daily searches use up your plan's usage limits, so check current pricing and limits.
</details>

<details>
<summary><b>I'm not technical. Can I still use it?</b></summary>
<br>
Yes. There's no code to write. You download a folder, open it in the Claude desktop app and paste one message. Claude guides you from there.
</details>

---

## ⚠️ Disclaimer

This is an independent community template. It is **not affiliated with or endorsed by** Anthropic, LinkedIn, Naukri, Indeed, Google or any employer. You're responsible for following each website's terms and for everything you submit or send. There's no guarantee of interviews or offers. Claude can make mistakes, so check everything before you use it. Provided "as is" under the [MIT License](LICENSE).

---

<div align="center">

### 🤝 Contribute

Found a new scam pattern? Got a better prompt? Want to translate this?<br>
See [**CONTRIBUTING.md**](CONTRIBUTING.md). PRs are welcome.

**If this helped your job hunt, give it a ⭐. It helps others find it.**

Made with ❤️ for job seekers everywhere.

</div>
