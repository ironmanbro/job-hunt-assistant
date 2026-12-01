# 11. Company-first job discovery

Check your target employers' own career pages instead of relying only on job portals.

## Set up once

```text
Help me build companies.json from companies.example.json. My target employers
are: [list]. For each, find its official careers page and check whether it uses
Greenhouse, Lever or Ashby. Tell me which ones don't, so we check those by hand.
Remove the example companies.
```

## Run

```text
Run: python tools/discover.py --verify --title "[role word]" --location "[city]" --location remote
Then, for open jobs in reports/discovered.csv that aren't in the Jobs tab yet,
follow CLAUDE.md: open each listing, scam-check it, score it and add it.
Also check the companies without a supported job board by opening their
careers pages. List any job already in my sheet that is now expired.
```

## What the tool does and doesn't do

| It does | It doesn't |
|---|---|
| Reads public Greenhouse, Lever and Ashby feeds. No login or API key | Cover Workday, Naukri, LinkedIn, Indeed or custom career sites |
| Shows the posting date (when the feed has one), first seen and last verified | Guess a missing date or salary |
| Marks a job expired when it leaves a feed that loaded successfully | Expire jobs when a feed fails |
| Merges the same URL, and the same company + title + location across sources | Merge separate openings from one source, or reworded titles |
| `--verify`: checks the careers page HTML links to that exact board | See links added by JavaScript, so real companies can show `unverified` |
| Copies salary text only when it recognises the format | Find every salary format. Read the listing |

Repeating a filter option means "any of these". `--location remote` includes remote jobs limited to **other countries**, so check eligibility.
`--mode remote`, `hybrid` or `onsite` narrows by work mode. Many listings don't state one, and this filter leaves them out.
