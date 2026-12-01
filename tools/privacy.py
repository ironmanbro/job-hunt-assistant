"""Privacy helpers: scan for sensitive data, export your data, delete your data.

    python tools/privacy.py scan              files Git would publish
    python tools/privacy.py scan --logs       reports/ and jobs/
    python tools/privacy.py export            zip your personal files (NOT encrypted)
    python tools/privacy.py delete            dry run: lists what would go
    python tools/privacy.py delete --confirm DELETE

Pattern matching can miss things and raise false alarms. Standard library only.
"""
import argparse, re, subprocess, sys, zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PERSONAL_FILES = ("profile.md", "screening_answers.md", "job-hunt-sheet.xlsx", "config.json", "companies.json")
PERSONAL_DIRS = ("CV", "jobs", "reports", "backups", "exports")
PATTERNS = (
    ("email", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("phone number", re.compile(r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")),
    ("Aadhaar-like number", re.compile(r"(?<![\d+])[2-9]\d{3}[ -]\d{4}[ -]\d{4}(?!\d)")),
    ("PAN-like ID", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")),
    ("password or key", re.compile(
        r"(?i)(?:password|passwd|otp|api[_-]?key|secret|token)\s*[:=]\s*[\"']?[^\s\"']{6,}"
        r"|\b(?:ghp_[A-Za-z0-9]{20,}|AIza[\w-]{20,}|sk-[A-Za-z0-9_-]{20,})")),
)
SAFE = re.compile(r"@(?:[\w-]+\.)*example(?:\.com|\.org)?$|\.example$|noreply|90000[ -]?00000", re.I)
BINARY = {".xlsx", ".docx", ".pdf", ".png", ".jpg", ".zip", ".pyc"}


def mask(value):
    return value[:2] + "*" * 6


def scan_text(text):
    """Return (line, kind, masked value). Never returns the value itself."""
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        for kind, pattern in PATTERNS:
            for m in pattern.finditer(line):
                if not SAFE.search(m.group(0)):
                    hits.append((n, kind, mask(m.group(0))))
    return hits


def publishable_files(root):
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, check=True).stdout.decode()
    except (OSError, subprocess.CalledProcessError):
        sys.exit("ERROR: not a Git folder, so nothing was scanned. Use --logs to scan reports/ and jobs/.")
    return [root / p for p in out.split("\0") if p]


def personal_paths(root):
    root = Path(root)
    found = [root / n for n in PERSONAL_FILES if (root / n).is_file()]
    for d in PERSONAL_DIRS:
        base = root / d
        if base.is_dir() and not base.is_symlink():
            found += [p for p in base.rglob("*") if p.is_file() and not p.is_symlink() and p.name != ".gitkeep"]
    return found


def export(root, out):
    out = Path(out)
    files = [p for p in personal_paths(root) if "exports" not in p.relative_to(root).parts[:1]]
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "x", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(root).as_posix())
    return out


def delete(root, confirm=None):
    root = Path(root)
    if not (root / "CLAUDE.md").is_file():
        sys.exit("ERROR: this doesn't look like the job-hunt folder. Nothing deleted.")
    if confirm != "DELETE":
        return []
    gone = []
    for p in personal_paths(root):
        p.unlink()
        gone.append(p.relative_to(root).as_posix())
    return gone


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").add_argument("--logs", action="store_true")
    sub.add_parser("export")
    sub.add_parser("delete").add_argument("--confirm")
    args = ap.parse_args(argv)

    if args.cmd == "scan":
        files = ([p for d in ("reports", "jobs") for p in (ROOT / d).rglob("*") if p.is_file()]
                 if args.logs else publishable_files(ROOT))
        total, skipped = 0, 0
        for p in files:
            if p.suffix.lower() in BINARY:
                skipped += 1
                continue
            if not p.is_file():
                continue
            for line, kind, masked in scan_text(p.read_text(encoding="utf-8", errors="replace")):
                print(f"{p.relative_to(ROOT).as_posix()}:{line}  {kind}  {masked}")
                total += 1
        print(f"{total} possible sensitive item(s). {skipped} binary file(s) NOT scanned.")
        return 1 if total else 0

    if args.cmd == "export":
        out = export(ROOT, ROOT / "exports" / f"my-data-{datetime.now():%Y%m%d-%H%M%S}.zip")
        print(f"Saved {out}\nThis ZIP is NOT encrypted. See docs/privacy.md before you move or share it.")
        return 0

    if args.confirm != "DELETE":
        delete(ROOT)
        paths = personal_paths(ROOT)
        print("DRY RUN. These would be permanently deleted:")
        print("\n".join("  " + p.relative_to(ROOT).as_posix() for p in paths) or "  (nothing)")
        print("\nTo delete, run: python tools/privacy.py delete --confirm DELETE")
        return 0
    for name in delete(ROOT, "DELETE"):
        print("deleted", name)
    print("Not removed: Gmail, job-portal accounts, Google Sheets, Claude chat history, Git history, "
          "or copies elsewhere. profile.md and screening_answers.md can be re-downloaded blank from the template.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
