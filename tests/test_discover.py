import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import discover as d


def job(**kw):
    base = dict(company="Acme", title="Data Analyst", location="Pune, India", url="https://x.example/1",
                posted_date="2026-01-01", work_mode="", salary="", source="greenhouse")
    base.update(kw)
    return base


class Parsers(unittest.TestCase):
    def test_greenhouse(self):
        raw = {"jobs": [{"title": "Data Analyst", "absolute_url": "https://b.example/jobs/1",
                         "location": {"name": "Remote - India"}, "first_published": "2026-01-02T10:00:00-05:00",
                         "updated_at": "2026-03-01T10:00:00-05:00",
                         "content": "&lt;p&gt;CTC: ₹8 - 11 LPA&lt;/p&gt;"}]}
        j = d.parse_greenhouse(raw, "Acme")[0]
        self.assertEqual((j["posted_date"], j["work_mode"], j["salary"]), ("2026-01-02", "Remote", "₹8 - 11 LPA"))

    def test_greenhouse_does_not_pass_off_updated_as_posted(self):
        raw = {"jobs": [{"title": "A", "absolute_url": "u", "updated_at": "2026-03-01T00:00:00Z"}]}
        self.assertEqual(d.parse_greenhouse(raw, "Acme")[0]["posted_date"], "")

    def test_lever(self):
        raw = [{"text": "Ops Lead", "hostedUrl": "https://l.example/2", "createdAt": 1767225600000,
                "categories": {"location": "Mumbai"}, "workplaceType": "hybrid",
                "salaryRange": {"currency": "INR", "min": 800000, "max": 1100000}}]
        j = d.parse_lever(raw, "Acme")[0]
        self.assertEqual((j["posted_date"], j["work_mode"], j["salary"]), ("2026-01-01", "Hybrid", "INR 800000-1100000"))

    def test_ashby_skips_unlisted(self):
        raw = {"jobs": [{"title": "A", "jobUrl": "u1", "location": "Delhi", "isRemote": True, "publishedAt": "2026-01-03T00:00:00Z"},
                        {"title": "B", "jobUrl": "u2", "isListed": False}]}
        jobs = d.parse_ashby(raw, "Acme")
        self.assertEqual([(j["title"], j["work_mode"]) for j in jobs], [("A", "Remote")])

    def test_bad_payload_raises(self):
        for parse in (d.parse_greenhouse, d.parse_lever, d.parse_ashby):
            with self.assertRaises(ValueError):
                parse({"error": "nope"}, "Acme")


class Salary(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(d.extract_salary("Pay: 12-15 LPA plus bonus"), "12-15 LPA")
        self.assertEqual(d.extract_salary("Range $90,000 - $110,000 yearly"), "$90,000 - $110,000")

    def test_ignores_unrelated_numbers(self):
        self.assertEqual(d.extract_salary("We raised $50 million. 3-5 years experience."), "")


class Dedup(unittest.TestCase):
    def test_tracking_params_removed_but_job_id_kept(self):
        self.assertEqual(d.canonical_url("https://A.example/jobs/?gh_jid=5&utm_source=li#top"),
                         "https://a.example/jobs?gh_jid=5")

    def test_same_job_different_urls_merges(self):
        out = d.dedupe([job(), job(url="https://y.example/abc", title="Data  Analyst ", source="lever")])
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["other_urls"], ["https://y.example/abc"])

    def test_same_source_separate_openings_are_kept(self):
        self.assertEqual(len(d.dedupe([job(), job(url="https://x.example/2")])), 2)

    def test_different_city_is_kept(self):
        self.assertEqual(len(d.dedupe([job(), job(url="u2", location="Delhi", source="lever")])), 2)


class State(unittest.TestCase):
    def test_new_then_expired_then_reopened(self):
        s = d.update_state({}, [job()], {("Acme", "greenhouse")}, "2026-02-01")
        rec = next(iter(s.values()))
        self.assertEqual((rec["status"], rec["first_seen"], rec["last_verified"]), ("open", "2026-02-01", "2026-02-01"))
        s = d.update_state(s, [], {("Acme", "greenhouse")}, "2026-02-02")
        rec = next(iter(s.values()))
        self.assertEqual((rec["status"], rec["last_verified"]), ("expired", "2026-02-01"))
        s = d.update_state(s, [job()], {("Acme", "greenhouse")}, "2026-02-03")
        rec = next(iter(s.values()))
        self.assertEqual((rec["status"], rec["first_seen"]), ("open", "2026-02-01"))

    def test_one_failed_board_does_not_expire_its_jobs(self):
        s = d.update_state({}, [job(source="lever")], {("Acme", "lever")}, "2026-02-01")
        s = d.update_state(s, [], {("Acme", "greenhouse")}, "2026-02-02")
        self.assertEqual(next(iter(s.values()))["status"], "open")

    def test_failed_fetch_never_expires(self):
        s = d.update_state({}, [job()], {("Acme", "greenhouse")}, "2026-02-01")
        s = d.update_state(s, [], set(), "2026-02-02")
        self.assertEqual(next(iter(s.values()))["status"], "open")


class Filters(unittest.TestCase):
    def test_location_mode_and_title(self):
        jobs = [job(), job(url="2", location="Remote", work_mode="Remote"), job(url="3", title="Chef")]
        self.assertEqual(len(d.filter_jobs(jobs, titles=["analyst"])), 2)
        self.assertEqual(len(d.filter_jobs(jobs, locations=["pune"])), 2)
        self.assertEqual([j["url"] for j in d.filter_jobs(jobs, modes=["remote"])], ["2"])


class CsvSafety(unittest.TestCase):
    def test_empty_stays_empty_and_formulas_are_neutralised(self):
        self.assertEqual(d.safe_cell(""), "")
        self.assertEqual(d.safe_cell("=HYPERLINK(1)"), "'=HYPERLINK(1)")
        self.assertEqual(d.safe_cell("$90k"), "$90k")


class Verify(unittest.TestCase):
    def test_board_linked_from_careers_page(self):
        c = {"ats": "greenhouse", "slug": "acme", "careers_url": "https://acme.example/careers"}
        self.assertEqual(d.verify_company(c, lambda u: '<a href="https://boards.greenhouse.io/acme">'), "verified")
        self.assertEqual(d.verify_company(c, lambda u: '<a href="https://boards.greenhouse.io/acmefake">'), "unverified")
        self.assertEqual(d.verify_company({"ats": "lever", "slug": "a"}, lambda u: ""), "unverified")


if __name__ == "__main__":
    unittest.main()
