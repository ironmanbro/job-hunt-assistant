"""Setup diagnostics.  python tools/doctor.py"""
import importlib.util, json, shutil, subprocess, sys
from pathlib import Path
import settings

ROOT = Path(__file__).resolve().parent.parent


def main():
    problems = 0

    def line(level, text):
        nonlocal problems
        problems += level == "FAIL"
        print(f"[{level:4}] {text}")

    line("OK" if sys.version_info >= (3, 10) else "FAIL", f"Python {sys.version.split()[0]} (needs 3.10+)")
    for module, use in (("openpyxl", "sheet and insights"), ("pypdf", "PDF resume checks")):
        have = importlib.util.find_spec(module) is not None
        line("OK" if have else "WARN", f"{module}: {'installed' if have else f'missing (only for {use}): pip install {module}'}")
    for name in ("CLAUDE.md", "profile.md", "screening_answers.md", "templates/job-hunt-sheet.xlsx", "docs/scam-checklist.md"):
        if not (ROOT / name).is_file():
            line("FAIL", f"missing file: {name}")
    resumes = [p for p in (ROOT / "CV" / "versions").glob("*") if p.name != ".gitkeep"]
    line("OK" if resumes else "WARN", f"original resume in CV/versions/: {len(resumes)}")
    line("OK" if (ROOT / "job-hunt-sheet.xlsx").is_file() else "WARN", "job-hunt-sheet.xlsx (copy it from templates/ during setup)")
    if (ROOT / "companies.json").is_file():
        try:
            n = len(json.loads((ROOT / "companies.json").read_text(encoding="utf-8-sig"))["companies"])
            line("OK", f"companies.json: {n} companies")
        except (ValueError, KeyError, TypeError) as e:
            line("FAIL", f"companies.json is invalid: {e}")
    config, issues = settings.load()
    for issue in issues:
        line("FAIL", issue)
    line("OK", f"Mode: {settings.mode(config)}; Gmail allowed: {config['allow_gmail']}; browser allowed: {config['allow_browser']}")
    if shutil.which("git") and (ROOT / ".git").exists():
        for name in ("job-hunt-sheet.xlsx", "config.json", "companies.json", "CV/versions/x.pdf", "reports/x.md", "jobs/x.md"):
            if subprocess.run(["git", "-C", str(ROOT), "check-ignore", "-q", name]).returncode:
                line("FAIL", f"{name} is NOT ignored by Git")
        line("WARN", "profile.md and screening_answers.md are tracked by Git: never push your filled-in copy to a public repo")
    print(f"\n{problems} problem(s). See docs/troubleshooting.md.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
