from pathlib import Path

import pymupdf
from docx import Document
from PIL import Image, ImageDraw
from openpyxl import Workbook

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

# 1. Create normal HR policy PDF
pdf = pymupdf.open()

page = pdf.new_page()
page.insert_text((72, 72), "COMPANY HR POLICY", fontsize=20)
page.insert_text(
    (72, 120),
    "HR-204: Annual Leave Policy\n"
    "Employees receive 20 days of annual leave per year.\n"
    "Leave requests must be submitted through the HR portal.\n"
    "Managers must approve leave before employees take time off.\n"
    "Unused leave is handled according to company policy.\n\n"
    "HR-205: Sick Leave Policy\n"
    "Employees must inform their manager when taking sick leave.\n"
    "Medical documentation may be requested for extended absence.\n\n"
    "HR-206: Working Hours\n"
    "The standard working week is 40 hours.\n"
    "Additional hours require manager approval.",
    fontsize=11,
)

pdf.save(DATA_DIR / "hr_policy.pdf")
pdf.close()

# 2. Create Word employee handbook
doc = Document()
doc.add_heading("Employee Handbook", 0)

doc.add_heading("Attendance", level=1)
doc.add_paragraph(
    "Employees should arrive on time and record their attendance "
    "using the company attendance system."
)

doc.add_heading("Leave Requests", level=1)
doc.add_paragraph(
    "Employees must submit leave requests through the HR portal. "
    "Manager approval is required before leave is taken."
)

doc.add_heading("Workplace Conduct", level=1)
doc.add_paragraph(
    "Employees must maintain professional behaviour, respect "
    "colleagues and protect confidential company information."
)

doc.add_heading("IT Security", level=1)
doc.add_paragraph(
    "Employees must use strong passwords and must not share "
    "their login credentials with others."
)

doc.save(DATA_DIR / "employee_handbook.docx")

print("Sample documents created successfully.")
print("1. hr_policy.pdf")
print("2. employee_handbook.docx")
print("Location:", DATA_DIR)


# 3. Create a scanned PDF page as an image
image = Image.new("RGB", (1200, 1600), "white")
draw = ImageDraw.Draw(image)

draw.text((100, 100), "COMPANY SAFETY POLICY", fill="black")
draw.text((100, 200), "SAF-101: Workplace Safety", fill="black")
draw.text(
    (100, 280),
    "Employees must report workplace hazards immediately.",
    fill="black",
)
draw.text(
    (100, 360),
    "Emergency exits must remain clear at all times.",
    fill="black",
)
draw.text(
    (100, 440),
    "Fire drills are conducted twice every year.",
    fill="black",
)
draw.text(
    (100, 520),
    "Safety equipment must be used in designated areas.",
    fill="black",
)

scanned_image = DATA_DIR / "scanned_safety_page.png"
image.save(scanned_image)

# Put the image into a PDF without an embedded text layer
safety_pdf = pymupdf.open()
page = safety_pdf.new_page(width=600, height=800)
page.insert_image(page.rect, filename=str(scanned_image))
safety_pdf.save(DATA_DIR / "safety_policy.pdf")
safety_pdf.close()

# 4. Create Excel workbook with two sheets
workbook = Workbook()

# Sheet 1: Leave balances
balance_sheet = workbook.active
balance_sheet.title = "Leave_Balances"

balance_sheet.append(["Employee_ID", "Employee_Name", "Department", "Leave_Balance"])
balance_sheet.append([101, "Arun", "IT", 12])
balance_sheet.append([102, "Priya", "HR", 15])
balance_sheet.append([103, "Rahul", "Finance", 8])
balance_sheet.append([104, "Meena", "IT", 18])

# Sheet 2: Leave history
history_sheet = workbook.create_sheet("Leave_History")

history_sheet.append(["Request_ID", "Employee_ID", "Leave_Type", "Days", "Status"])
history_sheet.append([501, 101, "Annual", 2, "Approved"])
history_sheet.append([502, 102, "Sick", 1, "Approved"])
history_sheet.append([503, 103, "Annual", 3, "Pending"])
history_sheet.append([504, 104, "Annual", 1, "Approved"])

workbook.save(DATA_DIR / "leave_records.xlsx")

print("Scanned PDF and Excel workbook created successfully.")
print("3. safety_policy.pdf")
print("4. leave_records.xlsx")
print("Excel sheets: Leave_Balances, Leave_History")
