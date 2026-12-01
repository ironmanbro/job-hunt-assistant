# Privacy and data flow

## Where your data is stored

Your files are stored in your folder by default. The kit has no server, account or analytics of its own.

**Stored locally doesn't mean it never leaves your computer.** When Claude reads a file, page or email, that content is sent to Anthropic to be processed. Check the privacy settings and data policy for your Claude account.

## Data flow

| What | Goes where | When |
|---|---|---|
| Anything Claude reads (resume, profile, pay, sheet, emails, pages) | Anthropic | Whenever you use the assistant |
| Request for a company's job feed (includes the company's board name, and your IP address as with any web request) | Greenhouse, Lever or Ashby | `tools/discover.py` |
| Careers page request | That company's website | `tools/discover.py --verify` |
| Web pages, form entries, attachments | The sites visited | Only with `allow_browser`, or if you submit them |
| Drafts and sent emails | Google, and recipients once sent | Only with `allow_gmail`, or if you copy them in |
| The tracker | Google | Only if you upload it to Google Sheets |

`resume_check.py`, `insights.py`, `privacy.py`, `backup.py` and `doctor.py` make no network requests themselves.

## Permissions

- `allow_gmail` and `allow_browser` are **off** by default. Claude also asks the first time in each session.
- These are instructions to Claude, **not a technical lock**. The real controls are your Claude app's permission prompts and which accounts are connected or signed in. Use a separate Chrome profile, and disconnect connectors you don't need.

## Never put in this folder

Passwords, OTPs, Aadhaar, PAN, passport or bank details. Also remove ID numbers from resumes before you add them.

## Check for sensitive data

```text
python tools/privacy.py scan          files Git would publish
python tools/privacy.py scan --logs   reports/ and jobs/
```

Results are masked. This is pattern matching: it can miss things (names, addresses, pay) and flag harmless ones. It doesn't read Word, Excel or PDF files, and it doesn't check Git history.

## Encryption

**The kit has no built-in encryption**, and an exported ZIP is not encrypted. Claude needs readable files while you use it. To protect data at rest, use proven free tools:
- [7-Zip](https://www.7-zip.org/): add the folder or export to a `.7z` archive with a password (AES-256), with "Encrypt file names" ticked. Delete the unencrypted copy afterwards.
- [VeraCrypt](https://veracrypt.io/): keep the whole folder in an encrypted container.
- Your system's disk or device encryption, if your edition has it.

Keep the password somewhere safe. A lost password usually means lost data.

## Export and delete

```text
python tools/privacy.py export
python tools/privacy.py delete                    (dry run)
python tools/privacy.py delete --confirm DELETE   (permanent)
```

This covers your profile, screening answers, tracker, `config.json`, `companies.json`, and everything in `CV/`, `jobs/`, `reports/`, `backups/` and `exports/`, **including export ZIPs**. Move an export you want to keep somewhere else first. Files you saved elsewhere in the folder aren't covered. Deletion isn't a secure wipe.

It **doesn't** remove: sent emails or Gmail drafts, applications on job portals, Google Sheets, Claude chat history, Git history, cloud-sync copies or anything you copied elsewhere. Delete those in each service. If you ever pushed personal data to GitHub, deleting the file isn't enough: make the repository private and see GitHub's guide on removing sensitive data.
