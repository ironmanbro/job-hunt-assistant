"""Copy the tracker to backups/ before bulk changes.  python tools/backup.py

To restore: close the sheet, then copy a backup over job-hunt-sheet.xlsx.
"""
import shutil, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def backup(sheet, folder):
    sheet, folder = Path(sheet), Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stem, n = f"{sheet.stem}-{datetime.now():%Y%m%d-%H%M%S}", 1
    target = folder / f"{stem}{sheet.suffix}"
    while target.exists():
        n += 1
        target = folder / f"{stem}-{n}{sheet.suffix}"
    shutil.copy2(sheet, target)
    return target


if __name__ == "__main__":
    source = ROOT / "job-hunt-sheet.xlsx"
    if not source.is_file():
        sys.exit("No job-hunt-sheet.xlsx to back up.")
    print(f"Saved {backup(source, ROOT / 'backups')}")
