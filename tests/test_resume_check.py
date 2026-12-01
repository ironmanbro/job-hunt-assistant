import csv, sys, tempfile, unittest, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import resume_check as r


def make_docx(path, body, extra=()):
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {ns}><w:body>{body}</w:body></w:document>")
        for name, text in extra:
            z.writestr(name, text.replace("<w:hdr>", f"<w:hdr {ns}>"))


def para(text):
    return f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>"


GOOD = "a@example.com +91 90000 00000 Experience Education Skills " + "word " * 200


class Keywords(unittest.TestCase):
    def test_three_buckets(self):
        res = r.compare_keywords(jd="Need SQL, Python, Tableau.", resume="SQL expert",
                                 profile="SQL and Python", terms=["SQL", "Python", "Tableau", "Excel"])
        self.assertEqual(res, {"in_resume": ["SQL"], "add_if_relevant": ["Python"], "not_in_profile": ["Tableau"]})

    def test_whole_words_only(self):
        res = r.compare_keywords("Java and R and C++", "JavaScript, React, C, R&D", "", ["Java", "R", "C++"])
        self.assertEqual(res["in_resume"], [])
        self.assertEqual(res["not_in_profile"], ["Java", "R", "C++"])


class Truth(unittest.TestCase):
    def test_flags_numbers_missing_from_profile(self):
        self.assertEqual(r.untraced_numbers("Cut costs 40% across 40+ stores, 2023", "40+ stores, 2023"), ["40%"])

    def test_large_numbers_flagged_but_contact_details_ignored(self):
        text = "a.b99@example.com +91 90000 00000 grew revenue to 5000000"
        self.assertEqual(r.untraced_numbers(text, ""), ["5000000"])

    def test_commas_ignored(self):
        self.assertEqual(r.untraced_numbers("2,000 users", "2000 users"), [])


class Files(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_clean_docx(self):
        make_docx(self.dir / "a.docx", para(GOOD))
        doc = r.read_resume(self.dir / "a.docx")
        self.assertIn("Experience", doc["text"])
        self.assertEqual(r.format_warnings(doc), [])

    def test_docx_layout_risks(self):
        make_docx(self.dir / "b.docx", "<w:tbl><w:tr><w:tc>" + para("Skills") + "</w:tc></w:tr></w:tbl><w:txbxContent/>",
                  [("word/header1.xml", "<w:hdr><w:p><w:r><w:t>a@example.com</w:t></w:r></w:p></w:hdr>")])
        text = " ".join(r.format_warnings(r.read_resume(self.dir / "b.docx")))
        for word in ("table", "text box", "header", "email", "Education", "short"):
            self.assertIn(word, text)

    def test_broken_file_fails_clearly(self):
        (self.dir / "c.docx").write_bytes(b"not a zip")
        with self.assertRaises(r.ResumeError):
            r.read_resume(self.dir / "c.docx")

    def test_unsupported_type(self):
        (self.dir / "c.doc").write_bytes(b"x")
        with self.assertRaises(r.ResumeError):
            r.read_resume(self.dir / "c.doc")

    def test_history_records_exact_version(self):
        f, h = self.dir / "cv.md", self.dir / "history.csv"
        f.write_text("one", encoding="utf-8")
        a = r.log_version(f, "Acme", "Analyst", h, "2026-02-01")
        f.write_text("two", encoding="utf-8")
        b = r.log_version(f, "Beta", "Ops", h, "2026-02-02")
        self.assertNotEqual(a["sha256"], b["sha256"])
        rows = list(csv.DictReader(h.read_text(encoding="utf-8").splitlines()))
        self.assertEqual([x["company"] for x in rows], ["Acme", "Beta"])
        self.assertEqual((self.dir / "sent" / a["archived_copy"]).read_text(encoding="utf-8"), "one")


if __name__ == "__main__":
    unittest.main()
