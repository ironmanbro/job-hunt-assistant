"""Builds templates/job-hunt-sheet.xlsx (Jobs, HR Contacts, How to use).

Run: python tools/make_sheet.py   (needs: pip install openpyxl)
"""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

OUT = Path(__file__).resolve().parent.parent / "templates" / "job-hunt-sheet.xlsx"
ROWS = 500
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
HEAD_FONT = Font(bold=True, color="FFFFFF")
YES_FILL = PatternFill("solid", fgColor="C6EFCE")
NO_FILL = PatternFill("solid", fgColor="EDEDED")
DONE_FILL = PatternFill("solid", fgColor="BDD7EE")
WARN_FILL = PatternFill("solid", fgColor="FFC7CE")


def col(ws, name):
    for c in ws[1]:
        if c.value == name:
            return c.column_letter
    raise KeyError(name)


def header(ws, cols):
    for i, (name, width) in enumerate(cols, 1):
        c = ws.cell(row=1, column=i, value=name)
        c.fill, c.font = HEAD_FILL, HEAD_FONT
        c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[c.column_letter].width = width
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:{ws.cell(row=1, column=len(cols)).column_letter}{ROWS}"
    ws.row_dimensions[1].height = 32


def dropdown(ws, letter, values, prompt):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True)
    dv.promptTitle, dv.prompt = "Choose", prompt
    ws.add_data_validation(dv)
    dv.add(f"{letter}2:{letter}{ROWS}")


def highlight(ws, letter, text, fill, span):
    ws.conditional_formatting.add(
        f"A2:{span}{ROWS}",
        FormulaRule(formula=[f'${letter}2="{text}"'], fill=fill),
    )


wb = Workbook()

# --- Jobs tab ---
jobs = wb.active
jobs.title = "Jobs"
header(jobs, [
    ("#", 6), ("Date found", 12), ("Company", 20), ("Role", 24), ("City", 14),
    ("Work mode", 11), ("Salary / CTC (as listed)", 18), ("Posted date", 12), ("Last verified", 12), ("Fit score (0-100)", 10), ("Why it fits / gaps", 45),
    ("Link", 30), ("Source", 14), ("Red flags", 22), ("Apply? (Yes/No)", 11), ("Batch #", 9), ("Status", 13),
    ("Resume used", 24), ("Date applied", 12), ("Follow-up date", 12), ("Notes", 30),
])
dropdown(jobs, col(jobs, "Apply? (Yes/No)"), ["Yes", "No"], "Yes = Claude prepares the application. You click Submit.")
dropdown(jobs, col(jobs, "Status"),
         ["Found", "Preparing", "Ready to submit", "In batch", "Applied", "Needs you", "Interview", "Offer", "Rejected", "Skipped", "Withdrawn"],
         "Claude updates this.")
dropdown(jobs, col(jobs, "Work mode"), ["Onsite", "Hybrid", "Remote"], "Work mode")
st = col(jobs, "Status")
highlight(jobs, st, "Applied", DONE_FILL, "U")
highlight(jobs, st, "Interview", YES_FILL, "U")
highlight(jobs, st, "Offer", YES_FILL, "U")
highlight(jobs, st, "Skipped", NO_FILL, "U")
highlight(jobs, st, "Rejected", NO_FILL, "U")
highlight(jobs, col(jobs, "Apply? (Yes/No)"), "Yes", YES_FILL, "U")
jobs.append([1, "2026-01-05", "Example Corp", "Data Analyst", "Mumbai", "Hybrid", "", "2026-01-03", "2026-01-05", 78,
             "Has SQL, Excel, Power BI. Gap: wants 3 yrs, you have 2.",
             "https://example.com/jobs/123", "Company site", "None found", "", "", "Found", "", "", "",
             "SAMPLE ROW - delete before use"])

# --- HR Contacts tab ---
hr = wb.create_sheet("HR Contacts")
header(hr, [
    ("#", 6), ("Company", 20), ("HR / recruiter name", 22), ("Email", 30),
    ("Where it was found (link)", 34), ("Red flags", 22), ("Date found", 12), ("For role (Job #)", 10),
    ("Email them? (Yes/No)", 11), ("Batch #", 9), ("Draft status", 14), ("Sent text (file)", 26), ("Resume attached", 24),
    ("Date sent", 12), ("Follow-up date", 12), ("Reply?", 10), ("Notes", 30),
])
dropdown(hr, col(hr, "Email them? (Yes/No)"), ["Yes", "No"], "Yes = Claude saves a Gmail draft. You read it and click Send.")
dropdown(hr, col(hr, "Draft status"), ["Not started", "Draft saved", "In batch", "Sent", "Sent by user", "Bounced", "Skipped"], "Claude updates this; you mark Sent.")
dropdown(hr, col(hr, "Reply?"), ["No reply", "Replied", "Not interested"], "Reply received?")
highlight(hr, col(hr, "Email them? (Yes/No)"), "Yes", YES_FILL, "Q")
highlight(hr, col(hr, "Draft status"), "Sent by user", DONE_FILL, "Q")
highlight(hr, col(hr, "Draft status"), "Sent", DONE_FILL, "Q")
highlight(hr, col(hr, "Draft status"), "Bounced", WARN_FILL, "Q")
hr.append([1, "Example Corp", "A. Recruiter", "careers@example.com",
           "https://example.com/careers (Contact section)", "None found", "2026-01-05", 1, "", "", "Not started", "",
           "", "", "", "", "SAMPLE ROW - delete before use"])

# --- How to use tab ---
howto = wb.create_sheet("How to use")
howto.column_dimensions["A"].width = 110
lines = [
    ("HOW TO USE THIS SHEET", True),
    ("", False),
    ("JOBS tab", True),
    ("1. Claude fills new rows with Status = Found, a fit score and the reasons.", False),
    ("2. You choose Yes or No in 'Apply? (Yes/No)'. That is all you do here.", False),
    ("3. Tell Claude: 'Process my Yes jobs' (see prompts/08-process-yes-jobs.md).", False),
    ("4. Claude tailors the resume and fills the form, then STOPS. You check and click Submit yourself.", False),
    ("", False),
    ("HR CONTACTS tab", True),
    ("1. Claude only adds emails published for hiring/work use, with the link where it found them. It never guesses.", False),
    ("2. You choose Yes in 'Email them? (Yes/No)'.", False),
    ("3. Tell Claude: 'Draft emails for my Yes HR contacts' (see prompts/09-email-hr-drafts.md).", False),
    ("4. Claude saves a Gmail DRAFT with the tailored resume attached. You read it and click Send yourself.", False),
    ("5. Change Draft status to 'Sent by user' after sending. Claude reminds you to follow up after 7 days.", False),
    ("", False),
    ("BATCH APPROVAL (optional, faster)", True),
    ("Tell Claude: 'Prepare a batch' (prompts/10-batch-approval.md). It groups your Yes rows into a batch with resumes, form answers and the exact email texts.", False),
    ("Review the batch file, then type 'Approve batch N'. Claude submits and sends exactly those items without asking again, with a cap of 10 applications and 10 emails a day.", False),
    ("Anything that needs a login, CAPTCHA or an unexpected answer is marked 'Needs you' for you to finish.", False),
    ("", False),
    ("RED FLAGS", True),
    ("Claude checks each job and contact against docs/scam-checklist.md. Never pay a fee or share Aadhaar, PAN or bank details before a written offer.", False),
    ("", False),
    ("PRIVACY", True),
    ("This sheet holds your job search. In Google Sheets keep sharing set to Restricted.", False),
    ("Delete the SAMPLE rows before you start.", False),
]
for i, (text, bold) in enumerate(lines, 1):
    c = howto.cell(row=i, column=1, value=text)
    c.font = Font(bold=bold, size=13 if i == 1 else 11)
    c.alignment = Alignment(wrap_text=True)

wb.move_sheet("How to use", offset=-2)
wb.active = 0
OUT.parent.mkdir(exist_ok=True)
wb.save(OUT)
print(f"Saved {OUT}")
