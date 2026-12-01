"""Resume compatibility check. This is NOT an employer ATS score.

    python tools/resume_check.py check CV/my.docx --jd jobs/jd.txt --profile profile.md
    python tools/resume_check.py log CV/my.pdf --company "Acme" --role "Analyst"

Standard library only. Reading PDFs also needs:  pip install pypdf
"""
import argparse, csv, hashlib, re, shutil, sys, zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SECTIONS = ("Experience", "Education", "Skills")


class ResumeError(Exception):
    pass


def _xml_text(root):
    return "\n".join("".join((n.text or "") if n.tag == W + "t" else " " if n.tag == W + "tab" else ""
                             for n in p.iter()) for p in root.iter(W + "p"))


def _read_docx(path):
    try:
        with zipfile.ZipFile(path) as z:
            body = ET.fromstring(z.read("word/document.xml"))
            edge = "\n".join(_xml_text(ET.fromstring(z.read(n))) for n in z.namelist()
                             if re.match(r"word/(header|footer)\d*\.xml$", n))
            images = any(n.startswith("word/media/") for n in z.namelist())
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
        raise ResumeError(f"{path.name} is not a readable .docx ({e})")
    tags = {n.tag.split("}")[-1] for n in body.iter()}
    multi = any(int(c.get(W + "num", "1")) > 1 for c in body.iter(W + "cols"))
    layout = [msg for hit, msg in (
        ("tbl" in tags, "Uses a table: some parsers read table cells in the wrong order."),
        ("txbxContent" in tags, "Uses a text box: its text is often skipped by parsers."),
        (multi, "Uses multiple columns: lines may be read out of order."),
        (images, "Contains an image: any text inside it cannot be read."),
        (bool(edge.strip()), "Has text in the header or footer: some parsers ignore it."),
    ) if hit]
    return {"text": _xml_text(body), "layout": layout, "pages": None}


def _read_pdf(path):
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ResumeError("Checking a PDF needs pypdf (free). Install it with: pip install pypdf")
    try:
        pages = PdfReader(str(path)).pages
        text = "\n".join(p.extract_text() or "" for p in pages)
    except Exception as e:
        raise ResumeError(f"{path.name} is not a readable PDF ({e})")
    return {"text": text, "layout": [], "pages": len(pages)}


def read_resume(path):
    path = Path(path)
    kind = path.suffix.lower()
    if not path.is_file():
        raise ResumeError(f"File not found: {path}")
    if kind == ".docx":
        return _read_docx(path)
    if kind == ".pdf":
        return _read_pdf(path)
    if kind in (".md", ".txt"):
        text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8-sig"), flags=re.S)
        return {"text": text, "layout": [], "pages": None}
    raise ResumeError(f"Unsupported file type: {kind or 'none'} (use .docx, .pdf, .md or .txt)")


def format_warnings(doc):
    text, out = doc["text"], list(doc["layout"])
    if not text.strip():
        return out + ["No text could be extracted. It may be a scanned image."]
    if not re.search(r"[\w.+-]+@[\w-]+\.\w+", text):
        out.append("No email address found in the main text.")
    if not re.search(r"\+?\d[\d ()-]{8,}\d", text):
        out.append("No phone number found in the main text.")
    out += [f"No '{s}' section heading found." for s in SECTIONS if not re.search(rf"\b{s}\b", text, re.I)]
    words = len(text.split())
    if words < 150:
        out.append(f"Very short ({words} words): check that all text was extracted.")
    if (doc["pages"] or 0) > 2:
        out.append(f"{doc['pages']} pages: consider 1 to 2.")
    if "�" in text or re.search(r"\(cid:\d+\)", text):
        out.append("Some characters did not extract correctly (font problem).")
    return out


def _has(term, text):
    return re.search(rf"(?<![A-Za-z0-9+#&]){re.escape(term)}(?![A-Za-z0-9+#&])", text, re.I) is not None


def compare_keywords(jd, resume, profile, terms):
    """Sort the terms the job description mentions. Literal matching only; no synonyms."""
    res = {"in_resume": [], "add_if_relevant": [], "not_in_profile": []}
    for t in terms:
        if _has(t, jd):
            res["in_resume" if _has(t, resume) else "add_if_relevant" if _has(t, profile) else "not_in_profile"].append(t)
    return res


def untraced_numbers(resume, profile):
    """Numbers in the resume that appear nowhere in the profile."""
    def find(s):
        s = re.sub(r"\S+@\S+|\+\d[\d ()-]{8,}\d|linkedin\.com\S*", " ", s)
        return re.findall(r"\d+(?:\.\d+)?%?", re.sub(r"(?<=\d),(?=\d)", "", s))
    known = set(find(profile))
    return sorted({n for n in find(resume) if n not in known})


def load_terms(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [x.strip() for x in lines if x.strip() and not x.startswith("#")]


def log_version(resume, company, role, history, today=None):
    """Keep an exact copy of the submitted file and record which job got it."""
    resume, history = Path(resume), Path(history)
    digest = hashlib.sha256(resume.read_bytes()).hexdigest()
    copy = f"{digest[:12]}{resume.suffix.lower()}"
    (history.parent / "sent").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(resume, history.parent / "sent" / copy)
    row = {"date": today or date.today().isoformat(), "company": company, "role": role,
           "file": resume.name, "archived_copy": copy, "sha256": digest}
    new = not history.exists()
    with history.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("resume")
    c.add_argument("--jd", type=Path, help="job description as a text file")
    c.add_argument("--profile", type=Path, default=ROOT / "profile.md")
    c.add_argument("--terms", type=Path, default=ROOT / "docs" / "skills-terms.txt")
    c.add_argument("--term", action="append", default=[], help="extra term from this JD (repeatable)")
    g = sub.add_parser("log")
    g.add_argument("resume")
    g.add_argument("--company", required=True)
    g.add_argument("--role", required=True)
    g.add_argument("--history", type=Path, default=ROOT / "CV" / "history.csv")
    args = ap.parse_args(argv)
    try:
        doc = read_resume(args.resume)
        if args.cmd == "log":
            row = log_version(args.resume, args.company, args.role, args.history)
            print(f"Logged {row['file']} for {row['company']} (copy: CV/sent/{row['archived_copy']})")
            return 0
        profile = args.profile.read_text(encoding="utf-8-sig")
        jd = args.jd.read_text(encoding="utf-8-sig") if args.jd else ""
        terms = list(dict.fromkeys(load_terms(args.terms) + args.term))
    except (ResumeError, OSError) as e:
        print(f"ERROR: {e}")
        return 1

    print("COMPATIBILITY CHECK (not an employer ATS score)\n")
    warnings = format_warnings(doc)
    print("File and layout:", "no problems detected" if not warnings else "")
    for w in warnings:
        print(f"  ! {w}")
    if jd:
        k = compare_keywords(jd, doc["text"], profile, terms)
        total = sum(map(len, k.values()))
        print(f"\nListed terms found in the job description: {total}; also in your resume: {len(k['in_resume'])}")
        for label, key in (("In your resume", "in_resume"),
                           ("In your profile but not this resume (add only if relevant)", "add_if_relevant"),
                           ("Not found in your profile (possible gap: do NOT add unless true)", "not_in_profile")):
            print(f"  {label}: {', '.join(k[key]) or 'none'}")
        print("  Matching is literal and limited to the term list. Read the full job description too.")
    extra = untraced_numbers(doc["text"], profile)
    print("\nNumbers not found in profile.md (confirm each):", ", ".join(extra) or "none")
    print("Layout on screen is not checked here. Open the final file and look at every page.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
