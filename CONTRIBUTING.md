# Contributing

Thanks for helping. This kit stays **free, honest and safe**, and every change has to keep it that way.

## Good contributions
- Clearer prompts, or fixes to wording that confused you
- New red-flag patterns for `docs/scam-checklist.md`, with a source if possible
- Screening-answer fields for other countries or portals
- More fictional examples in `examples/`
- Translations of the README

## Not accepted
- Bulk messaging, or any submit or send without both execution mode and an approved batch
- Anything that makes execution mode the default, or lets Claude switch it on
- Scrapers, email-guessing tools or anything that bypasses logins, CAPTCHAs or site limits
- Paid APIs, or tools that ask for the user's passwords
- Real personal data, including in examples. Use fictional people and `example.com`

## How to contribute
1. Fork the repo and create a branch.
2. Make your change. If you change the sheet's columns, edit `tools/make_sheet.py` and run `python tools/make_sheet.py`. Then update `CLAUDE.md` and the prompts to match.
3. Run `python -m unittest discover -s tests` and `python tools/privacy.py scan`. If prompts or rules changed, update `VERSION` and `CHANGELOG.md`.
4. Run the setup prompt in a fresh copy of the repo with a fictional resume to check that it still works.
5. Open a pull request that explains what changed and why.

## Reporting problems
Open an issue. Never paste your real resume, phone number, pay or emails into an issue.
