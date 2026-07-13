"""Generate demo HR policy PDF, salary slips, and media files for testing."""
import os
from fpdf import FPDF

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PDF_DIR = os.path.join(DATA_DIR, "pdfs")
MEDIA_DIR = os.path.join(DATA_DIR, "media")

os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(MEDIA_DIR, exist_ok=True)

class HRPolicyPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 8, "Next AI Technologies - HR Policy Document", align="C", new_x="LMARGIN", new_y="NEXT")
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(0, 51, 102)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def sub_section(self, title):
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 5, text)
        self.ln(2)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        x = self.get_x()
        self.cell(5, 5, chr(8226))
        self.multi_cell(0, 5, text)
        self.ln(1)

def generate_hr_policy():
    pdf = HRPolicyPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ---- Title Page ----
    pdf.add_page()
    pdf.ln(60)
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 15, "Next AI Technologies", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 16)
    pdf.cell(0, 12, "Employee HR Policy Handbook", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, "Version 3.2 - Effective January 2026", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(20)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, "This document is confidential and intended for Next AI Technologies employees only.", align="C", new_x="LMARGIN", new_y="NEXT")

    # ---- 1. Introduction ----
    pdf.add_page()
    pdf.section_title("1. Introduction")
    pdf.body_text(
        "Welcome to Next AI Technologies. This HR Policy Handbook outlines the employment policies, "
        "benefits, and expectations for all employees. These policies are designed to ensure a fair, "
        "productive, and safe work environment for everyone."
    )
    pdf.body_text(
        "These policies apply to all full-time and part-time employees unless otherwise specified. "
        "Contractors and interns may be subject to separate agreements. The HR department reserves "
        "the right to modify these policies with appropriate notice."
    )

    # ---- 2. Leave Policy ----
    pdf.add_page()
    pdf.section_title("2. Leave Policy")

    pdf.sub_section("2.1 Casual Leave")
    pdf.body_text(
        "All full-time employees are entitled to 12 days of Casual Leave per calendar year. "
        "Casual Leave can be taken for personal reasons, family events, or unexpected situations. "
        "These leaves must be approved by the reporting manager at least 2 days in advance. "
        "Unused Casual Leave cannot be carried forward to the next year. Part-time employees "
        "receive Casual Leave on a pro-rata basis."
    )

    pdf.sub_section("2.2 Sick Leave")
    pdf.body_text(
        "All full-time employees are entitled to 10 days of Sick Leave per calendar year. "
        "Sick Leave can be used for medical emergencies, doctor appointments, or illness. "
        "Employees must inform their manager within 2 hours of their shift start time if taking "
        "sick leave. For leaves exceeding 3 consecutive days, a medical certificate is required. "
        "Unused Sick Leave can be carried forward up to a maximum of 15 days."
    )

    pdf.sub_section("2.3 Earned Leave / Annual Leave")
    pdf.body_text(
        "Full-time employees earn 15 days of Earned Leave per calendar year. Earned Leave "
        "accrues at a rate of 1.25 days per month. Employees must have completed 6 months of "
        "service to be eligible for Earned Leave. Planned annual leave requires manager approval "
        "at least 1 week in advance. Unused Earned Leave can be carried forward up to 30 days. "
        "Upon resignation, accrued Earned Leave will be encashed as per company policy."
    )

    pdf.sub_section("2.4 Maternity Leave")
    pdf.body_text(
        "Female employees are entitled to 26 weeks (182 days) of Maternity Leave. Employees "
        "must have been employed for at least 80 days in the preceding 12 months to qualify. "
        "Maternity Leave can begin up to 8 weeks before the expected delivery date. Employees "
        "must provide a medical certificate confirming pregnancy. Paternity Leave of 5 working "
        "days is available for male employees whose spouse has given birth."
    )

    pdf.sub_section("2.5 Leave Application Process")
    pdf.body_text(
        "All leave applications must be submitted through the HR portal at least the required "
        "notice period in advance. Emergency leaves can be informed via phone or email to the "
        "reporting manager. Leave applications must include the type of leave, start date, end "
        "date, number of days, and reason. The reporting manager will respond within 24 hours. "
        "Employees must ensure all pending leaves are settled before the end of the calendar year."
    )

    # ---- 3. Work Hours and Attendance ----
    pdf.add_page()
    pdf.section_title("3. Work Hours and Attendance")

    pdf.sub_section("3.1 Standard Work Hours")
    pdf.body_text(
        "The standard work week is Monday through Friday, 9:00 AM to 6:00 PM, including a "
        "1-hour lunch break. Employees are expected to be at their workstations and ready to "
        "begin work by 9:00 AM. Flexible work hours are available subject to manager approval, "
        "with core hours from 10:00 AM to 4:00 PM during which all employees must be available."
    )

    pdf.sub_section("3.2 Attendance Policy")
    pdf.body_text(
        "Employees must mark their attendance daily using the biometric system or the HR "
        "portal. Late arrival beyond 15 minutes will be marked as half-day leave if not "
        "pre-approved. Three instances of unauthorized absence in a quarter will result in "
        "a written warning. Absenteeism beyond 5 consecutive days without notification will "
        "be treated as voluntary resignation."
    )

    pdf.sub_section("3.3 Work From Home")
    pdf.body_text(
        "Employees may work from home up to 2 days per week with prior manager approval. "
        "Work from home requests must be submitted at least 24 hours in advance. During work "
        "from home, employees must be reachable via company communication tools during core "
        "hours. Productivity metrics will be monitored. Extended work-from-home arrangements "
        "require HR approval."
    )

    # ---- 4. Compensation and Benefits ----
    pdf.add_page()
    pdf.section_title("4. Compensation and Benefits")

    pdf.sub_section("4.1 Salary Structure")
    pdf.body_text(
        "Salaries are disbursed on the last working day of each month. The salary structure "
        "includes Basic Pay, House Rent Allowance (HRA), Dearness Allowance (DA), and Special "
        "Allowance. Annual performance reviews will determine salary increments. Employees "
        "receive detailed salary slips each month via the HR portal."
    )

    pdf.sub_section("4.2 Health Insurance")
    pdf.body_text(
        "All full-time employees are covered under the company health insurance policy from "
        "the date of joining. The coverage includes hospitalization up to INR 500,000 per year, "
        "OPD coverage up to INR 10,000 per year, and maternity coverage up to INR 50,000. "
        "Family floater options are available at subsidized rates. To file a health insurance "
        "claim, employees must submit the claim form along with original medical bills, "
        "doctor's prescription, and discharge summary within 7 days of treatment."
    )

    pdf.sub_section("4.3 Other Benefits")
    pdf.body_text(
        "Employees are entitled to the following benefits:\n"
        "- Travel allowance for official trips (reimbursed with valid receipts)\n"
        "- Internet reimbursement of INR 1,500 per month for work-from-home employees\n"
        "- Gym membership reimbursement up to INR 5,000 per quarter\n"
        "- Professional development budget of INR 25,000 per year\n"
        "- Company-sponsored lunch on Fridays\n"
        "- Annual company retreat (5 days, expenses covered)"
    )

    # ---- 5. Code of Conduct ----
    pdf.add_page()
    pdf.section_title("5. Code of Conduct")

    pdf.sub_section("5.1 General Conduct")
    pdf.body_text(
        "All employees are expected to maintain professional behavior at all times. "
        "Discrimination, harassment, or any form of disrespectful behavior will not be "
        "tolerated. Employees must maintain confidentiality of company data and intellectual "
        "property. Personal use of company resources should be minimal and reasonable."
    )

    pdf.sub_section("5.2 Dress Code")
    pdf.body_text(
        "The company follows a business casual dress code from Monday to Thursday. "
        "Fridays are casual dress days. Formal attire is required for client meetings and "
        "external events. Employees are expected to maintain a neat and professional appearance."
    )

    pdf.sub_section("5.3 IT and Data Security")
    pdf.body_text(
        "Employees must use strong passwords and change them every 90 days. Company "
        "devices must not be used for illegal activities. Personal devices connecting to the "
        "company network must have updated antivirus software installed. Data classified as "
        "confidential must not be shared with unauthorized personnel. VPN must be used when "
        "accessing company resources from external networks. Any security incidents must be "
        "reported to the IT department within 1 hour."
    )

    # ---- 6. Performance Management ----
    pdf.add_page()
    pdf.section_title("6. Performance Management")

    pdf.sub_section("6.1 Probation Period")
    pdf.body_text(
        "All new employees undergo a probation period of 6 months from the date of joining. "
        "During probation, employees will be evaluated monthly by their reporting manager. "
        "Probation may be extended by up to 3 months if performance is not satisfactory. "
        "Upon successful completion, employees are confirmed in their roles. Benefits such as "
        "Earned Leave and health insurance family floater become fully available after "
        "confirmation."
    )

    pdf.sub_section("6.2 Performance Reviews")
    pdf.body_text(
        "Performance reviews are conducted twice a year: mid-year review in June and annual "
        "review in December. Reviews evaluate performance against KPIs, project completion, "
        "team collaboration, and skill development. Rating categories are: Outstanding (5), "
        "Exceeds Expectations (4), Meets Expectations (3), Needs Improvement (2), and "
        "Unsatisfactory (1). Promotions and salary increments are based on performance ratings."
    )

    # ---- 7. Resignation and Separation ----
    pdf.add_page()
    pdf.section_title("7. Resignation and Separation")

    pdf.sub_section("7.1 Notice Period")
    pdf.body_text(
        "The notice period for resignation is 60 days for all full-time employees. "
        "During the notice period, employees are expected to complete their regular "
        "responsibilities and assist with knowledge transfer. The company may waive all or "
        "part of the notice period at its discretion. Employees serving notice period are "
        "eligible for all benefits until their last working day."
    )

    pdf.sub_section("7.2 Exit Process")
    pdf.body_text(
        "Resigning employees must submit a formal resignation letter to their reporting "
        "manager and HR. Exit interviews will be conducted by HR within 1 week of receiving "
        "resignation. Employees must return all company property including laptop, ID card, "
        "access cards, and any confidential documents on their last working day. Full and "
        "final settlement will be processed within 30 days of the last working day."
    )

    pdf.sub_section("7.3 Full and Final Settlement")
    pdf.body_text(
        "The full and final settlement includes: salary for days worked in the final month, "
        "encashment of accrued but unused Earned Leave (up to 30 days), gratuity as per the "
        "Payment of Gratuity Act for employees who have completed 5 years of service, and "
        "any other dues. Deductions will include notice period shortfall if applicable, loan "
        "recoveries, and other pending dues."
    )

    # ---- 8. Holidays ----
    pdf.add_page()
    pdf.section_title("8. Holidays")

    pdf.body_text(
        "The company observes the following gazetted holidays in 2026:\n\n"
        "January 26 - Republic Day\n"
        "March 14 - Holi\n"
        "March 29 - Good Friday\n"
        "April 14 - Ambedkar Jayanti\n"
        "April 18 - Ram Navami\n"
        "August 15 - Independence Day\n"
        "August 19 - Raksha Bandhan\n"
        "September 7 - Janmashtami\n"
        "October 2 - Gandhi Jayanti\n"
        "October 10 - Dussehra\n"
        "October 31 - Diwali\n"
        "November 16 - Guru Nanak Jayanti\n"
        "December 25 - Christmas\n\n"
        "Employees may also avail 2 optional holidays from a list published by HR at the "
        "start of each year. Optional holidays must be applied for at least 1 week in advance."
    )

    # ---- 9. Grievance Redressal ----
    pdf.add_page()
    pdf.section_title("9. Grievance Redressal")

    pdf.body_text(
        "Any employee with a workplace concern or grievance should first discuss it with "
        "their reporting manager. If the issue is not resolved within 1 week, the employee "
        "may escalate to HR through the grievance portal. HR will acknowledge the complaint "
        "within 2 working days and aim to resolve it within 2 weeks. Anonymous complaints "
        "are also accepted through the secure grievance portal. Retaliation against employees "
        "who raise grievances in good faith is strictly prohibited."
    )

    # ---- 10. Training and Development ----
    pdf.add_page()
    pdf.section_title("10. Training and Development")

    pdf.body_text(
        "Next AI Technologies is committed to the professional growth of its employees. "
        "The Learning and Development team organizes quarterly training sessions covering "
        "technical skills, soft skills, and leadership development. Each employee must complete "
        "a minimum of 40 training hours per year. Employees can access online learning platforms "
        "including Udemy for Business and Coursera. Certifications relevant to an employee's "
        "role can be reimbursed upon successful completion."
    )

    # Save
    pdf_path = os.path.join(PDF_DIR, "hr_policy.pdf")
    pdf.output(pdf_path)
    print(f"Created: {pdf_path} ({os.path.getsize(pdf_path)} bytes, {pdf.page_no()} pages)")
    return pdf_path


def generate_salary_slip(employee_id, name, basic, hra, da, special, deductions, month, year):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 12, "Next AI Technologies", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Salary Slip", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, f"{month} {year}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    # Employee details
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 7, "Employee Details", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Employee ID: {employee_id}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Name: {name}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Department: Engineering", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Designation: Software Engineer", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Bank Name: State Bank of India", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Account No: XXXXXXXX1234", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Earnings table
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(80, 7, "Earnings", border=1)
    pdf.cell(30, 7, "Amount (INR)", border=1, align="R")
    pdf.cell(40, 7, "", border=0)
    pdf.cell(30, 7, "Deductions", border=1)
    pdf.cell(20, 7, "Amount", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(80, 6, "Basic Pay", border=1)
    pdf.cell(30, 6, f"{basic:,.0f}", border=1, align="R")
    pdf.cell(40, 6, "", border=0)
    pdf.cell(30, 6, "PF", border=1)
    pdf.cell(20, 6, f"{deductions['pf']:,.0f}", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.cell(80, 6, "House Rent Allowance", border=1)
    pdf.cell(30, 6, f"{hra:,.0f}", border=1, align="R")
    pdf.cell(40, 6, "", border=0)
    pdf.cell(30, 6, "Professional Tax", border=1)
    pdf.cell(20, 6, f"{deductions['pt']:,.0f}", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.cell(80, 6, "Dearness Allowance", border=1)
    pdf.cell(30, 6, f"{da:,.0f}", border=1, align="R")
    pdf.cell(40, 6, "", border=0)
    pdf.cell(30, 6, "Income Tax", border=1)
    pdf.cell(20, 6, f"{deductions['tax']:,.0f}", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.cell(80, 6, "Special Allowance", border=1)
    pdf.cell(30, 6, f"{special:,.0f}", border=1, align="R")
    pdf.cell(40, 6, "", border=0)
    pdf.cell(30, 6, "Insurance", border=1)
    pdf.cell(20, 6, f"{deductions['insurance']:,.0f}", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.cell(80, 6, "", border=0)
    pdf.cell(30, 6, "", border=0)
    pdf.cell(40, 6, "", border=0)
    pdf.cell(30, 6, "", border=0)
    pdf.cell(20, 6, "", border=0, new_x="LMARGIN", new_y="NEXT")

    # Totals
    pdf.set_font("Helvetica", "B", 10)
    gross = basic + hra + da + special
    total_ded = sum(deductions.values())
    net = gross - total_ded

    pdf.cell(80, 7, "Gross Earnings", border=1)
    pdf.cell(30, 7, f"{gross:,.0f}", border=1, align="R")
    pdf.cell(40, 7, "", border=0)
    pdf.cell(30, 7, "Total Deductions", border=1)
    pdf.cell(20, 7, f"{total_ded:,.0f}", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(8)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(0, 51, 102)
    pdf.cell(0, 8, f"Net Pay: INR {net:,.0f}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    pdf.set_font("Helvetica", "I", 8)
    pdf.cell(0, 5, "This is a computer-generated salary slip and does not require a signature.", align="C", new_x="LMARGIN", new_y="NEXT")

    filename = f"salary_slip_{employee_id.lower()}.pdf"
    filepath = os.path.join(MEDIA_DIR, filename)
    pdf.output(filepath)
    print(f"Created: {filepath}")
    return filepath


def create_video_placeholder():
    """Create a simple placeholder video info file."""
    readme_path = os.path.join(MEDIA_DIR, "VIDEO_INSTRUCTIONS.txt")
    content = (
        "HEALTH INSURANCE CLAIM INSTRUCTIONAL VIDEO\n"
        "===========================================\n\n"
        "Place your health insurance claim walkthrough video at:\n"
        "data/media/health_insurance_claim.mp4\n\n"
        "The video should cover:\n"
        "1. How to access the health insurance portal\n"
        "2. Filling out the claim form\n"
        "3. Required documents (medical bills, prescription, discharge summary)\n"
        "4. Submission process and timeline\n"
        "5. Claim tracking and follow-up\n\n"
        "Supported formats: MP4, MOV, AVI\n"
        "Recommended: MP4 with H.264 codec\n\n"
        "Until the video is placed, the bot will inform users that the video is\n"
        "being prepared and share the claim process text instead.\n"
    )
    with open(readme_path, "w") as f:
        f.write(content)
    print(f"Created: {readme_path}")


def main():
    print("=" * 60)
    print("Generating Demo Data for RAG Telegram HR Bot")
    print("=" * 60)
    print()

    # Generate HR Policy PDF
    print("[1/4] Generating HR Policy PDF...")
    generate_hr_policy()
    print()

    # Generate Salary Slips
    print("[2/4] Generating Salary Slips...")
    generate_salary_slip("1001", "John Doe", 45000, 18000, 9000, 12000,
                         {"pf": 5400, "pt": 200, "tax": 3500, "insurance": 1500},
                         "June", 2026)
    generate_salary_slip("1002", "Jane Smith", 55000, 22000, 11000, 15000,
                         {"pf": 6600, "pt": 200, "tax": 5200, "insurance": 1500},
                         "June", 2026)
    generate_salary_slip("1003", "Bob Wilson", 38000, 15200, 7600, 10000,
                         {"pf": 4560, "pt": 200, "tax": 2400, "insurance": 1500},
                         "June", 2026)
    print()

    # Create video placeholder
    print("[3/4] Creating video placeholder...")
    create_video_placeholder()
    print()

    # Verify files
    print("[4/4] Verifying generated files...")
    pdf_file = os.path.join(PDF_DIR, "hr_policy.pdf")
    if os.path.exists(pdf_file):
        print(f"  HR Policy: {pdf_file} ({os.path.getsize(pdf_file):,} bytes)")

    for f in os.listdir(MEDIA_DIR):
        fpath = os.path.join(MEDIA_DIR, f)
        if os.path.isfile(fpath) and f != "VIDEO_INSTRUCTIONS.txt":
            print(f"  Media: {fpath} ({os.path.getsize(fpath):,} bytes)")

    print()
    print("=" * 60)
    print("Demo data generation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
