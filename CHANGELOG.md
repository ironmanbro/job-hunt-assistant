# Changelog

The version covers prompts, rules (`CLAUDE.md`) and the sheet layout. Check this before updating your copy.

## 1.2.0
**Behaviour change:** the assistant is now **prepare-only by default**. Sending or submitting needs `"execution_mode": true` in `config.json` **and** an approved batch.
- Fixed: `CLAUDE.md` and the README described two different permission models.
- No approval allows getting past a site's security controls.
- **Sheet layout changed:** new statuses and columns, plus Interviews and Activity tabs. See "Upgrading" in `docs/troubleshooting.md`.
- Added insights, privacy (scan, export, delete), backup and diagnostics tools, a sample dataset, privacy and troubleshooting guides.

## 1.1.0
Company-first job discovery, resume compatibility check, prompts 11 and 12.

## 1.0.0
First release, including batch approval.
