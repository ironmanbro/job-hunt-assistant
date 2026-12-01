import sys, tempfile, unittest, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import backup, privacy, settings

# Built from pieces so this file doesn't trip the repository's own privacy scan.
PAN = "ABCDE" + "1234F"
AADHAAR = "2345 " + "6789 " + "0123"
EMAIL = "someone" + "@" + "realmail.in"
PHONE = "+91 " + "98765 " + "43210"
KEY = "api_key = " + "abcd1234efgh5678"


class Settings(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "config.json"
            p.write_text(text, encoding="utf-8")
            return settings.load(p)

    def test_missing_file_is_prepare_only(self):
        s, _ = settings.load(Path("nope.json"))
        self.assertEqual((s["execution_mode"], s["allow_gmail"], s["allow_browser"]), (False, False, False))

    def test_only_real_true_switches_on(self):
        for value in ('"true"', "1", '"yes"', "null"):
            s, problems = self.load('{"execution_mode": %s}' % value)
            self.assertIs(s["execution_mode"], False)
            self.assertTrue(problems)
        self.assertIs(self.load('{"execution_mode": true}')[0]["execution_mode"], True)

    def test_broken_file_is_prepare_only(self):
        s, problems = self.load('{"execution_mode": true,')
        self.assertIs(s["execution_mode"], False)
        self.assertTrue(problems)

    def test_caps_cannot_be_raised(self):
        self.assertEqual(self.load('{"max_emails_per_day": 500}')[0]["max_emails_per_day"], 10)


class Scan(unittest.TestCase):
    def test_finds_and_masks(self):
        hits = privacy.scan_text("\n".join([PAN, AADHAAR, EMAIL, PHONE, KEY]))
        self.assertEqual(sorted(h[1] for h in hits), ["Aadhaar-like number", "PAN-like ID", "email", "password or key", "phone number"])
        shown = " ".join(h[2] for h in hits)
        for secret in (PAN, AADHAAR, EMAIL, PHONE, "abcd1234efgh5678"):
            self.assertNotIn(secret, shown)

    def test_ignores_examples(self):
        self.assertEqual(privacy.scan_text("a@example.com t@co.example +91 90000 00000 1+a@users.noreply.github.com"), [])


class Data(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ("CLAUDE.md", "README.md", "profile.md", "job-hunt-sheet.xlsx", "config.json",
                     "CV/.gitkeep", "CV/versions/cv.docx", "jobs/1.md", "reports/r.md", "backups/b.xlsx",
                     "examples/keep.md"):
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x", encoding="utf-8")

    def test_export_contains_only_personal_files(self):
        out = privacy.export(self.root, self.root / "exports" / "e.zip")
        names = set(zipfile.ZipFile(out).namelist())
        self.assertIn("CV/versions/cv.docx", names)
        self.assertNotIn("README.md", names)
        self.assertNotIn("CV/.gitkeep", names)

    def test_delete_needs_exact_confirmation(self):
        for word in (None, "delete", "yes"):
            self.assertEqual(privacy.delete(self.root, word), [])
            self.assertTrue((self.root / "profile.md").exists())

    def test_delete_removes_personal_data_only(self):
        gone = privacy.delete(self.root, "DELETE")
        self.assertIn("profile.md", gone)
        self.assertFalse((self.root / "jobs/1.md").exists())
        for kept in ("README.md", "CLAUDE.md", "CV/.gitkeep", "examples/keep.md"):
            self.assertTrue((self.root / kept).exists(), kept)

    def test_refuses_a_folder_that_is_not_the_kit(self):
        (self.root / "CLAUDE.md").unlink()
        with self.assertRaises(SystemExit):
            privacy.delete(self.root, "DELETE")

    def test_backup_makes_distinct_copies(self):
        sheet = self.root / "job-hunt-sheet.xlsx"
        a = backup.backup(sheet, self.root / "backups")
        b = backup.backup(sheet, self.root / "backups")
        self.assertNotEqual(a, b)
        self.assertEqual(b.read_text(encoding="utf-8"), "x")


if __name__ == "__main__":
    unittest.main()
