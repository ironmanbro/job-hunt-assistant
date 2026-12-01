"""Builds the tracker template and a fictional sample dataset.

Run: python tools/make_sheet.py   (needs: pip install openpyxl)
"""
from datetime import date, timedelta
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "job-hunt-sheet.xlsx"
SAMPLE = ROOT / "examples" / "sample-data" / "job-hunt-sheet.xlsx"
ROWS = 500
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
HEAD_FONT = Font(bold=True, color="FFFFFF")
FILLS = {"green": "C6EFCE", "grey": "EDEDED", "blue": "BDD7EE", "red": "FFC7CE"}
STATUSES = ["Discovered", "Verified", "Fit assessed", "Approved", "Resume tailored", "Submitted",
            "Recruiter contacted", "Interview scheduled", "Interview completed", "Offer", "Rejected",
            "Withdrawn", "Needs you", "Skipped"]

JOBS = [("#", 6), ("Date found", 12), ("Company", 20), ("Role", 24), ("Role type", 14), ("City", 14),
        ("Work mode", 11), ("Salary / CTC (as listed)", 18), ("Listed max CTC", 10), ("Expected CTC", 10),
        ("Posted date", 12), ("Last verified", 12), ("Fit score (0-100)", 10), ("Why it fits / gaps", 45),
        ("Missing skills", 24), ("Link", 30), ("Source", 14), ("Red flags", 22), ("Apply? (Yes/No)", 11),
        ("Batch #", 9), ("Status", 18), ("Resume used", 24), ("Resume variant", 14), ("Date applied", 12),
        ("First response date", 12), ("Follow-up date", 12), ("Rejection reason", 24), ("Offered CTC", 10),
        ("Notes", 30)]
CONTACTS = [("#", 6), ("Company", 20), ("HR / recruiter name", 22), ("Email", 30),
            ("Where it was found (link)", 34), ("Phone (only if shared for hiring)", 18), ("Profile link", 26),
            ("Red flags", 22), ("Date found", 12), ("For role (Job #)", 10), ("Email them? (Yes/No)", 11),
            ("Batch #", 9), ("Draft status", 14), ("Sent text (file)", 26), ("Resume attached", 24),
            ("Date sent", 12), ("Follow-up date", 12), ("Last contact", 12), ("Reply?", 14), ("Notes", 30)]
INTERVIEWS = [("Job #", 8), ("Company", 20), ("Round", 18), ("Date", 12), ("Time (with timezone)", 18),
              ("Mode / link", 28), ("Interviewer", 20), ("Outcome", 16), ("Notes", 40)]
ACTIVITY = [("Date", 12), ("Job #", 8), ("Company", 20), ("Event", 22), ("Details", 60), ("Notes", 30)]

HOWTO = [
    "HOW TO USE THIS SHEET", "",
    "By default the assistant is PREPARE-ONLY: it prepares, and you click every Submit and Send.", "",
    "Jobs: Claude adds jobs with a fit score. You choose Yes or No in 'Apply? (Yes/No)'.",
    "HR Contacts: your recruiter database. Only published hiring emails, with the link where each was found.",
    "Interviews: one row per interview round.",
    "Activity: history of status changes, follow-ups and messages. Add rows; don't overwrite them.",
    "Status order: " + " > ".join(STATUSES[:12]) + ". Also: Needs you, Skipped.",
    "For insights, fill Role type, Resume variant, Date applied and First response date consistently.",
    "CTC columns are numbers only, in one unit (for example 9.5 for 9.5 LPA).",
    "Insights and reminders: python tools/insights.py. Reminders aren't pushed to you unless you schedule it.", "",
    "Execution mode is optional and off by default. See prompts/10-batch-approval.md.",
    "It never covers getting past a CAPTCHA, login or any other site security control.", "",
    "Never pay a fee or share Aadhaar, PAN or bank details before a written offer. See docs/scam-checklist.md.",
    "PRIVACY: this sheet holds your job search. Keep Google Sheets sharing Restricted. See docs/privacy.md.",
    "Delete the SAMPLE rows before you start.",
]


def letter(ws, name):
    for c in ws[1]:
        if c.value == name:
            return c.column_letter
    raise KeyError(name)


def tab(wb, title, columns):
    ws = wb.create_sheet(title)
    for i, (name, width) in enumerate(columns, 1):
        c = ws.cell(row=1, column=i, value=name)
        c.fill, c.font = HEAD_FILL, HEAD_FONT
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[c.column_letter].width = width
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:{ws.cell(row=1, column=len(columns)).column_letter}{ROWS}"
    ws.row_dimensions[1].height = 32
    return ws


def dropdown(ws, column, values):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"{letter(ws, column)}2:{letter(ws, column)}{ROWS}")


def highlight(ws, column, value, colour):
    last = ws.cell(row=1, column=ws.max_column).column_letter
    fill = PatternFill("solid", fgColor=FILLS[colour])
    ws.conditional_formatting.add(
        f"A2:{last}{ROWS}", FormulaRule(formula=[f'${letter(ws, column)}2="{value}"'], fill=fill))


def add(ws, record):
    head = [c.value for c in ws[1]]
    unknown = set(record) - set(head)
    if unknown:
        raise KeyError(unknown)
    ws.append([record.get(h) for h in head])


def build():
    wb = Workbook()
    howto = wb.active
    howto.title = "How to use"
    howto.column_dimensions["A"].width = 115
    for i, text in enumerate(HOWTO, 1):
        c = howto.cell(row=i, column=1, value=text)
        c.font = Font(bold=i in (1, 3), size=13 if i == 1 else 11)
        c.alignment = Alignment(wrap_text=True)

    jobs = tab(wb, "Jobs", JOBS)
    dropdown(jobs, "Apply? (Yes/No)", ["Yes", "No"])
    dropdown(jobs, "Status", STATUSES)
    dropdown(jobs, "Work mode", ["Onsite", "Hybrid", "Remote"])
    for value, colour in (("Submitted", "blue"), ("Interview scheduled", "green"), ("Offer", "green"),
                          ("Needs you", "red"), ("Skipped", "grey"), ("Rejected", "grey")):
        highlight(jobs, "Status", value, colour)
    highlight(jobs, "Apply? (Yes/No)", "Yes", "green")

    contacts = tab(wb, "HR Contacts", CONTACTS)
    dropdown(contacts, "Email them? (Yes/No)", ["Yes", "No"])
    dropdown(contacts, "Draft status", ["Not started", "Draft saved", "Sent", "Sent by user", "Bounced", "Needs you", "Skipped"])
    dropdown(contacts, "Reply?", ["No reply", "Replied", "Not interested"])
    highlight(contacts, "Email them? (Yes/No)", "Yes", "green")
    highlight(contacts, "Draft status", "Sent", "blue")
    highlight(contacts, "Draft status", "Sent by user", "blue")
    highlight(contacts, "Draft status", "Bounced", "red")

    tab(wb, "Interviews", INTERVIEWS)
    activity = tab(wb, "Activity", ACTIVITY)
    dropdown(activity, "Event", ["Status change", "Follow-up sent", "Email sent", "Reply received", "Call", "Note"])
    wb.active = 1
    return wb


def template():
    wb = build()
    add(wb["Jobs"], {"#": 1, "Date found": "2026-01-05", "Company": "Example Corp", "Role": "Data Analyst",
                     "City": "Mumbai", "Work mode": "Hybrid", "Fit score (0-100)": 78,
                     "Why it fits / gaps": "Has SQL, Excel, Power BI. Gap: wants 3 yrs, you have 2.",
                     "Link": "https://example.com/jobs/123", "Source": "Company site", "Red flags": "None found",
                     "Status": "Fit assessed", "Notes": "SAMPLE ROW - delete before use"})
    add(wb["HR Contacts"], {"#": 1, "Company": "Example Corp", "HR / recruiter name": "A. Recruiter",
                            "Email": "careers@example.com", "Where it was found (link)": "https://example.com/careers",
                            "Red flags": "None found", "For role (Job #)": 1, "Draft status": "Not started",
                            "Notes": "SAMPLE ROW - delete before use"})
    return wb


def sample():
    """24 invented applications so the insights can be tried without real data."""
    wb = build()
    start = date(2026, 1, 5)
    for n in range(1, 25):
        analytics = n % 2 == 0
        applied = start + timedelta(days=n)
        interview, replied = n % 6 == 0, n % 3 == 0
        record = {"#": n, "Date found": applied - timedelta(days=2), "Company": f"Sample Co {(n % 5) + 1}",
                  "Role": "Data Analyst" if analytics else "Operations Analyst",
                  "Role type": "Analytics" if analytics else "Operations",
                  "Source": ["Company site", "Job portal", "Referral"][n % 3],
                  "Resume variant": "analytics" if analytics else "operations",
                  "Expected CTC": 10, "Listed max CTC": 8 if n % 4 == 0 else 12,
                  "Missing skills": "Tableau" if n % 3 == 1 else "AWS" if n % 5 == 0 else None,
                  "Link": f"https://example.com/jobs/{n}", "Apply? (Yes/No)": "Yes", "Date applied": applied,
                  "First response date": applied + timedelta(days=4) if replied else None,
                  "Follow-up date": applied + timedelta(days=7),
                  "Status": "Interview completed" if interview else "Rejected" if replied else "Submitted",
                  "Notes": "Fictional data"}
        add(wb["Jobs"], record)
        if interview:
            add(wb["Interviews"], {"Job #": n, "Company": record["Company"], "Round": "Round 1",
                                   "Date": applied + timedelta(days=10), "Notes": "Fictional data"})
    return wb


if __name__ == "__main__":
    for path, make in ((TEMPLATE, template), (SAMPLE, sample)):
        path.parent.mkdir(parents=True, exist_ok=True)
        make().save(path)
        print(f"Saved {path}")
