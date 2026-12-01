"""Application insights from the tracker. Counts only; patterns are not proof of cause.

    python tools/insights.py [job-hunt-sheet.xlsx] [--out reports/weekly.md]

Needs: pip install openpyxl
"""
import argparse, re, sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN_SAMPLE = 5
INTERVIEW = {"Interview scheduled", "Interview completed", "Offer"}
CLOSED = {"Rejected", "Withdrawn", "Skipped", "Offer"}


def as_date(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    try:
        return date.fromisoformat(str(v).strip()[:10])
    except ValueError:
        return None


def number(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def stage(r, interviewed):
    """(applied, responded, interviewed, offered) for one job row."""
    applied = bool(r.get("Date applied"))
    offer = r.get("Status") == "Offer" or number(r.get("Offered CTC")) is not None
    interview = offer or r.get("Status") in INTERVIEW or str(r.get("#")) in interviewed
    responded = interview or bool(r.get("First response date"))
    return applied, applied and responded, applied and interview, applied and offer


def funnel(rows, interviewed=frozenset()):
    totals = [sum(x) for x in zip(*(stage(r, interviewed) for r in rows))] or [0, 0, 0, 0]
    return dict(zip(("applied", "responded", "interviewed", "offers"), totals))


def by_group(rows, column, interviewed):
    groups = {}
    for r in rows:
        if r.get("Date applied"):
            groups.setdefault(str(r.get(column) or "(blank)").strip(), []).append(r)
    out = []
    for name, members in groups.items():
        f = funnel(members, interviewed)
        enough = f["applied"] >= MIN_SAMPLE
        out.append(dict(f, name=name,
                        response_rate=round(100 * f["responded"] / f["applied"]) if enough else None,
                        interview_rate=round(100 * f["interviewed"] / f["applied"]) if enough else None))
    return sorted(out, key=lambda g: (-g["applied"], g["name"]))


def missing_skills(rows):
    count = Counter()
    for r in rows:
        count.update({s.strip().lower() for s in re.split(r"[;,]", str(r.get("Missing skills") or "")) if s.strip()})
    return sorted(count.items(), key=lambda x: (-x[1], x[0]))


def pay_split(rows):
    """Applications where the listed maximum is below expected pay, versus the rest with both known."""
    known = [r for r in rows if r.get("Date applied")
             and number(r.get("Expected CTC")) is not None and number(r.get("Listed max CTC")) is not None]
    below = [r for r in known if number(r["Listed max CTC"]) < number(r["Expected CTC"])]
    return below, [r for r in known if r not in below]


def reminders(rows, interviews, today):
    due = [r for r in rows if r.get("Status") not in CLOSED | INTERVIEW
           and (d := as_date(r.get("Follow-up date"))) and d <= today]
    soon = [i for i in interviews if (d := as_date(i.get("Date"))) and today <= d <= today + timedelta(days=7)]
    return due, sorted(soon, key=lambda i: as_date(i["Date"]))


def read_tab(book, name):
    if name not in book.sheetnames:
        return []
    values = book[name].iter_rows(values_only=True)
    head = next(values, ())
    rows = [dict(zip(head, v)) for v in values if any(x not in (None, "") for x in v)]
    return [r for r in rows if "SAMPLE ROW" not in str(r.get("Notes") or "")]


def report(jobs, interviews, today):
    done = {str(i.get("Job #")) for i in interviews}
    f = funnel(jobs, done)
    out = ["# Job search insights", "", f"As of {today}. Counts come from your tracker. "
           f"Rates appear only for groups with {MIN_SAMPLE}+ applications. A pattern is not proof of cause.", "",
           f"**Applied {f['applied']} · Responses {f['responded']} · Reached interview {f['interviewed']} · Offers {f['offers']}**"]
    for label, column in (("Role type", "Role type"), ("Company", "Company"),
                          ("Job source", "Source"), ("Resume version", "Resume variant")):
        out += ["", f"## By {label.lower()}", "",
                f"| {label} | Applied | Responses | Interviews | Offers | Response rate | Interview rate |",
                "|---|--:|--:|--:|--:|--:|--:|"]
        for g in by_group(jobs, column, done):
            rates = [("too few" if g[k] is None else f"{g[k]}%") for k in ("response_rate", "interview_rate")]
            name = g["name"].replace("|", "/")
            out.append(f"| {name} | {g['applied']} | {g['responded']} | {g['interviewed']} | {g['offers']} | {rates[0]} | {rates[1]} |")
    out += ["", "## Skills most often missing", ""]
    out += [f"- {s}: {n} job(s)" for s, n in missing_skills(jobs)[:10]] or ["- None recorded"]
    out += ["", "## Expected pay", ""]
    below, within = pay_split(jobs)
    for label, group in (("Listed maximum below your expectation", below), ("Listed maximum meets it", within)):
        g = funnel(group, done)
        out.append(f"- {label}: {g['applied']} applications, {g['responded']} responses, {g['interviewed']} interviews")
    if min(len(below), len(within)) < MIN_SAMPLE:
        out.append("- Too few jobs with stated pay to compare these.")
    offers = [r for r in jobs if number(r.get("Offered CTC")) is not None and number(r.get("Expected CTC")) is not None]
    out += [f"- Offer from {r.get('Company')}: {number(r['Offered CTC']):g} against {number(r['Expected CTC']):g} expected" for r in offers]
    reasons = Counter(str(r["Rejection reason"]).strip() for r in jobs if r.get("Rejection reason"))
    out += ["", "## Rejection reasons recorded", ""] + ([f"- {k}: {n}" for k, n in reasons.most_common()] or ["- None recorded"])
    due, soon = reminders(jobs, interviews, today)
    out += ["", "## Interviews in the next 7 days", ""]
    out += [f"- {as_date(i['Date'])}: {i.get('Company')} ({i.get('Round') or 'round not set'})" for i in soon] or ["- None"]
    out += ["", "## Follow-ups due", ""]
    out += [f"- #{r.get('#')} {r.get('Company')}: due {as_date(r['Follow-up date'])}" for r in due] or ["- None"]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sheet", nargs="?", default=ROOT / "job-hunt-sheet.xlsx", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args(argv)
    try:
        from openpyxl import load_workbook
        book = load_workbook(args.sheet, data_only=True, read_only=True)
    except ImportError:
        print("ERROR: needs openpyxl. Install it with: pip install openpyxl")
        return 1
    except Exception as e:
        print(f"ERROR: could not open {args.sheet}: {e}")
        return 1
    jobs = read_tab(book, "Jobs")
    missing = {"Date applied", "Role type", "Resume variant"} - set(next(book["Jobs"].iter_rows(values_only=True), ())) \
        if "Jobs" in book.sheetnames else {"Jobs tab"}
    if missing:
        print(f"ERROR: this sheet is missing: {', '.join(sorted(missing))}. Copy your rows into the new template.")
        return 1
    text = report(jobs, read_tab(book, "Interviews"), date.today())
    book.close()
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Saved {args.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
