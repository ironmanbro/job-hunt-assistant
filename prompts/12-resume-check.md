# 12. Resume intelligence

```text
For job [N]: save the full job description as jobs/[N]-jd.txt. Tailor a resume
from profile.md using the [finance / consulting / analytics / operations]
variant. Then run tools/resume_check.py check on it with that JD, adding
--term for important requirements missing from docs/skills-terms.txt.
Show me:
1. Achievement map: each key responsibility -> the exact profile.md fact that
   supports it, marked Strong, Partial or No evidence
2. Genuine gaps (don't add them to the resume)
3. File and layout warnings, and any numbers not found in profile.md
Don't give an ATS score.
```

## Role variants

A variant changes **order and emphasis only**, never facts. Save as `CV/<variant>-<company>.docx`.

| Variant | Lead with |
|---|---|
| Finance | Accuracy, controls, reporting, financial tools, certifications |
| Consulting | Problem solved, your role, result, stakeholders |
| Analytics | Data tools, data size, automation, decisions supported |
| Operations | Process improvements, turnaround time, volume, quality |

## Final file check (before you submit)

1. Export the final DOCX or PDF.
2. Run the check on **that exported file**. PDF checks need `pip install pypdf` (free; Claude asks before installing).
3. **Open it and look at every page.** The script can't see overlaps, cut-off lines or bad page breaks.
4. After you submit, record which version went where:

```text
python tools/resume_check.py log CV/[file] --company "[company]" --role "[role]"
```

This saves an exact copy in `CV/sent/` and a row in `CV/history.csv`. Both stay private.
