# 10. Execution mode: batch approval (off by default)

By default the kit is **prepare-only**: you click every Submit and Send. This optional mode lets Claude submit and send the exact items you approve.

**Before you switch it on:** many job sites, including LinkedIn, restrict automated use, and your account could be limited. A submission or email can't be taken back.

## Switch it on (you do this, not Claude)

1. Copy `config.example.json` to `config.json`.
2. Set `"execution_mode": true`. For emails, also set `"allow_gmail": true`. For websites, set `"allow_browser": true`.
3. Check with `python tools/doctor.py`.

Set `execution_mode` back to `false` at any time.

## Step 1: Prepare

```text
Prepare a batch from my Yes rows. Re-check each listing is open and run the
scam check. For each item, say whether the site allows automated submission
and how you checked. Save resumes, form answers and exact email texts in
reports/batch-[N].md. Submit and send nothing yet.
```

## Step 2: Review

Read `reports/batch-[N].md`: every job link, resume, form answer, recipient, source of the address, subject, body and attachment. To drop one, say "Remove item 3 from batch N". Then type:

```text
Approve batch [N]
```

## Step 3: Run

```text
Run approved batch [N] exactly as written.
```

Claude submits and sends only those items, unchanged, within your daily caps, and records each one before starting the next.

## What approval never covers

**An approval is not permission to get around a site's security.** At a CAPTCHA, login, OTP, assessment, rate limit, block, unexpected question or site rule against automation, Claude stops that item and marks it `Needs you`. It doesn't retry or work around it.

Your Claude app may also ask for its own confirmation before sending or submitting. These limits are instructions Claude follows, **not a technical lock**. Watch the run.
