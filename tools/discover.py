"""Company-first job discovery from official career-page job boards.

Reads companies.json, fetches each company's public Greenhouse, Lever or Ashby
job feed (no login, no API key), removes duplicates, tracks when each job was
first seen and last verified, and marks jobs that disappear as expired.

    python tools/discover.py --verify --title analyst --location pune --location remote

Standard library only.
"""
import argparse, csv, html, json, re, sys, urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
FEEDS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true",
}
BOARD_HOSTS = {
    "greenhouse": r"(?:boards|job-boards)(?:\.eu)?\.greenhouse\.io/(?:embed/job_board(?:/js)?\?for=)?",
    "lever": r"jobs(?:\.eu)?\.lever\.co/",
    "ashby": r"jobs\.ashbyhq\.com/",
}
TRACKING = re.compile(r"^(utm_.*|gh_src|lever-source.*|lever-origin|source|src|ref|trk)$", re.I)
_AMT = r"\d[\d,]*(?:\.\d+)?"
_SEP = r"\s*(?:-|–|—|to)\s*"
SALARY = re.compile(
    rf"(?:(?:₹|INR|Rs\.?)\s*)?{_AMT}(?:{_SEP}(?:(?:₹|INR|Rs\.?)\s*)?{_AMT})?\s*(?:LPA\b|lakhs?\s+per\s+annum)"
    rf"|(?:\$|£|€|₹)\s?{_AMT}[kK]?{_SEP}(?:\$|£|€|₹)\s?{_AMT}[kK]?",
    re.I,
)


def get_text(url):
    req = urllib.request.Request(url, headers={"User-Agent": "job-hunt-assistant"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(text or ""))).strip()


def extract_salary(text):
    """Return the salary text exactly as written, or '' if none is stated."""
    m = SALARY.search(text or "")
    return m.group(0).strip() if m else ""


def _mode(declared, location):
    for text in (declared or "", location or ""):
        t = text.lower().replace("-", "").replace("_", "")
        for word, label in (("hybrid", "Hybrid"), ("remote", "Remote"), ("onsite", "Onsite")):
            if word in t:
                return label
    return ""


def _job(company, source, title, url, location="", posted="", mode="", salary=""):
    return {"company": company, "title": (title or "").strip(), "location": (location or "").strip(),
            "work_mode": _mode(mode, location), "posted_date": posted, "salary": salary,
            "url": url, "source": source}


def _require(rows, source):
    if not isinstance(rows, list):
        raise ValueError(f"unexpected {source} response")
    return rows


def parse_greenhouse(raw, company):
    rows = _require(raw.get("jobs") if isinstance(raw, dict) else None, "greenhouse")
    return [_job(company, "greenhouse", r.get("title"), r.get("absolute_url"),
                 (r.get("location") or {}).get("name"), (r.get("first_published") or "")[:10], "",
                 extract_salary(plain(r.get("content")))) for r in rows]


def parse_lever(raw, company):
    out = []
    for r in _require(raw, "lever"):
        made = r.get("createdAt")
        posted = datetime.fromtimestamp(made / 1000, timezone.utc).date().isoformat() if made else ""
        pay = r.get("salaryRange") or {}
        salary = (f"{pay.get('currency', '')} {pay['min']}-{pay['max']}".strip()
                  if pay.get("min") and pay.get("max") else extract_salary(r.get("descriptionPlain")))
        out.append(_job(company, "lever", r.get("text"), r.get("hostedUrl"),
                        (r.get("categories") or {}).get("location"), posted, r.get("workplaceType"), salary))
    return out


def parse_ashby(raw, company):
    rows = _require(raw.get("jobs") if isinstance(raw, dict) else None, "ashby")
    out = []
    for r in rows:
        if r.get("isListed") is False:
            continue
        pay = (r.get("compensation") or {}).get("compensationTierSummary")
        mode = r.get("workplaceType") or ("remote" if r.get("isRemote") else "")
        out.append(_job(company, "ashby", r.get("title"), r.get("jobUrl"), r.get("location"),
                        (r.get("publishedAt") or "")[:10], mode,
                        pay or extract_salary(r.get("descriptionPlain"))))
    return out


PARSERS = {"greenhouse": parse_greenhouse, "lever": parse_lever, "ashby": parse_ashby}


def canonical_url(url):
    p = urlsplit(url or "")
    query = urlencode(sorted((k, v) for k, v in parse_qsl(p.query) if not TRACKING.match(k)))
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), query, ""))


def _norm(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def match_key(j):
    return "|".join(_norm(j[k]) for k in ("company", "title", "location"))


def dedupe(jobs):
    """Merge the same URL, and the same company+title+location seen on DIFFERENT sources.

    Two URLs from one source are treated as two real openings.
    """
    out, by_url, by_key = [], {}, {}
    for j in jobs:
        url = canonical_url(j["url"])
        if url in by_url:
            continue
        twin = next((o for o in by_key.get(match_key(j), []) if j["source"] not in o["_sources"]), None)
        if twin:
            twin["other_urls"].append(j["url"])
            twin["_sources"].add(j["source"])
            by_url[url] = twin
            continue
        new = dict(j, other_urls=[], _sources={j["source"]})
        out.append(new)
        by_url[url] = new
        by_key.setdefault(match_key(j), []).append(new)
    for j in out:
        del j["_sources"]
    return out


def update_state(state, jobs, fetched_ok, today):
    """state is keyed by canonical URL. A job expires only if its own (company, source) feed was fetched."""
    state = {k: dict(v) for k, v in state.items()}
    seen = set()
    for j in jobs:
        key = canonical_url(j["url"])
        seen.add(key)
        first = state.get(key, {}).get("first_seen", today)
        state[key] = dict(j, first_seen=first, last_verified=today, status="open")
    for key, rec in state.items():
        if key not in seen and (rec["company"], rec["source"]) in fetched_ok:
            rec["status"] = "expired"
    return state


def filter_jobs(jobs, titles=(), locations=(), modes=()):
    def keep(j):
        title, where = j["title"].lower(), f"{j['location']} {j['work_mode']}".lower()
        return ((not titles or any(t.lower() in title for t in titles))
                and (not locations or any(x.lower() in where for x in locations))
                and (not modes or j["work_mode"].lower() in [m.lower() for m in modes]))
    return [j for j in jobs if keep(j)]


def verify_company(company, fetch=get_text):
    """'verified' only if the company's own careers page links to this job board."""
    page_url = company.get("careers_url")
    if not page_url:
        return "unverified"
    try:
        page = fetch(page_url)
    except Exception:
        return "unverified"
    pattern = BOARD_HOSTS[company["ats"]] + re.escape(company["slug"]) + r"(?![A-Za-z0-9_-])"
    return "verified" if re.search(pattern, page, re.I) else "unverified"


def safe_cell(v):
    """Stop spreadsheet formulas hidden in job-board text."""
    return "'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v


def fetch_company(company, fetch=get_text):
    url = FEEDS[company["ats"]].format(slug=company["slug"])
    return PARSERS[company["ats"]](json.loads(fetch(url)), company["name"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--companies", default=ROOT / "companies.json", type=Path)
    ap.add_argument("--state", default=ROOT / "jobs" / "discovered.json", type=Path)
    ap.add_argument("--out", default=ROOT / "reports" / "discovered.csv", type=Path)
    ap.add_argument("--title", action="append", default=[], help="title contains (repeatable)")
    ap.add_argument("--location", action="append", default=[], help="location contains (repeatable)")
    ap.add_argument("--mode", action="append", default=[], choices=["remote", "hybrid", "onsite"])
    ap.add_argument("--verify", action="store_true", help="check each careers page links to its job board")
    args = ap.parse_args(argv)
    if not args.companies.exists():
        sys.exit(f"{args.companies} not found. Copy companies.example.json to companies.json and edit it.")
    companies = json.loads(args.companies.read_text(encoding="utf-8"))["companies"]

    found, ok, failed, checks, failures = [], set(), set(), {}, []
    for c in companies:
        try:
            jobs = fetch_company(c)
        except Exception as e:
            failed.add((c.get("name"), c.get("ats")))
            failures.append(f"{c.get('name')}: {type(e).__name__}: {e}")
            continue
        ok.add((c["name"], c["ats"]))
        found += jobs
        if args.verify:
            checks[c["name"]] = verify_company(c)
        print(f"{c['name']}: {len(jobs)} open jobs" + (f" ({checks[c['name']]})" if args.verify else ""))

    found = dedupe(found)
    for j in found:
        j["company_check"] = checks.get(j["company"], "not checked")
    old = json.loads(args.state.read_text(encoding="utf-8")) if args.state.exists() else {}
    state = update_state(old, found, ok - failed, date.today().isoformat())
    args.state.parent.mkdir(parents=True, exist_ok=True)
    args.state.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")

    # Filters apply to the report only, so filtered-out jobs are never mistaken for expired ones.
    shown = filter_jobs(list(state.values()), args.title, args.location, args.mode)
    shown = [j for j in shown if j["status"] == "open" or old.get(canonical_url(j["url"]), {}).get("status") == "open"]
    fields = ["status", "company", "title", "location", "work_mode", "salary", "posted_date",
              "first_seen", "last_verified", "company_check", "source", "url", "other_urls"]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fields, extrasaction="ignore")
        w.writeheader()
        for j in sorted(shown, key=lambda x: x["posted_date"], reverse=True):
            row = dict(j, other_urls=" ".join(j.get("other_urls", [])))
            w.writerow({k: safe_cell(v) for k, v in row.items()})

    open_n = sum(j["status"] == "open" for j in shown)
    print(f"\n{open_n} open matching jobs, {len(shown) - open_n} newly expired. Report: {args.out}")
    if failures:
        print("Could not check (their jobs were NOT marked expired):\n  " + "\n  ".join(failures))
    return 1 if failures and not ok else 0


if __name__ == "__main__":
    sys.exit(main())
