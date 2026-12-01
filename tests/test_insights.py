import sys, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import insights as i


def row(**kw):
    base = {"#": 1, "Company": "Acme", "Role": "Analyst", "Role type": "Data", "Source": "Company site",
            "Resume variant": "analytics", "Status": "Submitted", "Date applied": "2026-01-01",
            "First response date": None, "Missing skills": "", "Follow-up date": None,
            "Expected CTC": None, "Listed max CTC": None, "Offered CTC": None, "Rejection reason": ""}
    base.update(kw)
    return base


class Funnel(unittest.TestCase):
    def test_not_submitted_is_not_counted(self):
        self.assertEqual(i.funnel([row(**{"Date applied": None, "Status": "Approved"})])["applied"], 0)

    def test_interview_remembered_after_rejection(self):
        f = i.funnel([row(**{"#": 7, "Status": "Rejected"})], interviewed={"7"})
        self.assertEqual((f["applied"], f["responded"], f["interviewed"], f["offers"]), (1, 1, 1, 0))

    def test_silent_rejection_status_is_not_a_response(self):
        self.assertEqual(i.funnel([row(Status="Rejected")])["responded"], 0)


class Groups(unittest.TestCase):
    def test_small_groups_get_no_rate(self):
        g = i.by_group([row() for _ in range(4)], "Source", set())
        self.assertEqual(g[0]["interview_rate"], None)

    def test_rate_when_enough(self):
        rows = [row(**{"#": n}) for n in range(5)]
        g = i.by_group(rows, "Source", {"0"})
        self.assertEqual((g[0]["applied"], g[0]["interview_rate"]), (5, 20))


class Other(unittest.TestCase):
    def test_missing_skills_counted_once_per_job(self):
        rows = [row(**{"Missing skills": "Tableau; AWS; tableau"}), row(**{"Missing skills": "Tableau"})]
        self.assertEqual(i.missing_skills(rows)[0], ("tableau", 2))

    def test_pay_split_skips_unknown_pay(self):
        rows = [row(**{"Expected CTC": 10, "Listed max CTC": 8}), row(**{"Expected CTC": 10, "Listed max CTC": 12}), row()]
        below, within = i.pay_split(rows)
        self.assertEqual((len(below), len(within)), (1, 1))

    def test_reminders(self):
        rows = [row(**{"Follow-up date": "2026-01-08"}),
                row(**{"Follow-up date": "2026-01-08", "Status": "Rejected"})]
        interviews = [{"Job #": 1, "Company": "Acme", "Date": date(2026, 1, 12), "Round": "HR"},
                      {"Job #": 2, "Company": "Old", "Date": "2025-12-01", "Round": "HR"}]
        due, soon = i.reminders(rows, interviews, date(2026, 1, 10))
        self.assertEqual((len(due), [s["Company"] for s in soon]), (1, ["Acme"]))

    def test_bad_date_does_not_crash(self):
        self.assertIsNone(i.as_date("next week"))


if __name__ == "__main__":
    unittest.main()
