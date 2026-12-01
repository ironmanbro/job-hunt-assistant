# Troubleshooting

Start with `python tools/doctor.py`.

| Problem | What to do |
|---|---|
| `python` not found | Install Python 3.10+ from python.org. The prompts work without it; the tools don't |
| `openpyxl` or `pypdf` missing | `pip install openpyxl pypdf` |
| `companies.json not found` | Copy `companies.example.json` to `companies.json` and edit it |
| A company fails in discovery | Check the `ats` and `slug` against its job board URL. Its saved jobs aren't marked expired |
| Company shows `unverified` | The link to the board wasn't found in the page HTML. Check the careers page yourself |
| No salary in results | The listing may not state it, or uses a format the tool doesn't recognise |
| Insights says columns are missing | Your sheet is from an older version. See "Upgrading" below |
| Insights says "too few" | Under 5 applications in that group. Keep tracking |
| "Permission denied" saving the sheet | Close it in Excel, then retry |
| Sheet damaged or wrongly edited | Close it and copy the latest file in `backups/` over `job-hunt-sheet.xlsx` |
| A run stopped halfway | Ask Claude to check the sheet, batch file and Activity tab first. If unsure whether something was sent, check the Sent folder or portal. **Don't resend blindly** |
| Claude won't send or submit | That's the default. See `prompts/10-batch-approval.md` |
| Execution mode seems ignored | `config.json` needs `true` without quotes. Run the doctor |
| Claude sees the wrong account | Stop. Use a separate Chrome profile |
| CAPTCHA, login or "unusual activity" | Handle it yourself. Don't retry or work around it |

## Upgrading from an older version

1. `python tools/backup.py`
2. Copy `templates/job-hunt-sheet.xlsx` to a new file.
3. Copy your old rows across, matching **column names**. Positions have changed.
4. Map old statuses: `Found` → `Discovered` or `Fit assessed`; `Applied` → `Submitted`; `Interview` → `Interview scheduled` or `Interview completed`; `Preparing`, `Ready to submit`, `In batch` → `Resume tailored`.
5. Read `CHANGELOG.md`.

## Other countries

Set `country`, `currency` and `pay_unit` in `config.json`, and use the same unit in the sheet's CTC columns. These tell Claude which conventions to use; the scripts don't convert currencies. The scam-checklist reporting contacts and screening fields are India-specific, so replace them with your local ones.
