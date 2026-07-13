import os
import json
from dotenv import load_dotenv

load_dotenv()

from llm import get_llm

llm = get_llm()

EMPLOYEE_DATA = {
    "1001": {"name": "John Doe", "casual_leaves": 12, "sick_leaves": 10, "earned_leaves": 15},
    "1002": {"name": "Jane Smith", "casual_leaves": 8, "sick_leaves": 10, "earned_leaves": 12},
    "1003": {"name": "Bob Wilson", "casual_leaves": 10, "sick_leaves": 8, "earned_leaves": 10},
}

SALARY_SLIPS = {
    "1001": "salary_slip_1001.pdf",
    "1002": "salary_slip_1002.pdf",
    "1003": "salary_slip_1003.pdf",
}

HEALTH_INSURANCE_VIDEO = "health_insurance_claim.mp4"
MEDIA_DIR = os.path.join(os.path.dirname(__file__), "data", "media")

def get_employee_id(telegram_id: int) -> str:
    mapping = {
        123456789: "1001",
        987654321: "1002",
        555555555: "1003",
    }
    return mapping.get(telegram_id, "1001")

def handle_leave_balance(telegram_id: int) -> str:
    emp_id = get_employee_id(telegram_id)
    emp = EMPLOYEE_DATA.get(emp_id)

    if not emp:
        return "Employee record not found. Please contact HR."

    return (
        f"Leave Balance for {emp['name']} (ID: {emp_id}):\n"
        f"- Casual Leave: {emp['casual_leaves']} days\n"
        f"- Sick Leave: {emp['sick_leaves']} days\n"
        f"- Earned Leave: {emp['earned_leaves']} days"
    )

def extract_leave_details(message: str) -> dict:
    system = """Extract leave request details. Return ONLY valid JSON with keys:
    leave_type, start_date, end_date, num_days, reason.
    Default leave_type to "Casual Leave" if not specified.
    Dates must be in YYYY-MM-DD format.
    If any field is missing, use null."""

    try:
        return llm.generate_json(system, [{"role": "user", "content": message}])
    except (json.JSONDecodeError, Exception):
        return {}

def handle_apply_leave(telegram_id: int, message: str) -> str:
    emp_id = get_employee_id(telegram_id)
    emp = EMPLOYEE_DATA.get(emp_id)

    if not emp:
        return "Employee record not found. Please contact HR."

    details = extract_leave_details(message)

    leave_type = details.get("leave_type", "Casual Leave")
    start_date = details.get("start_date")
    end_date = details.get("end_date")
    num_days = details.get("num_days")
    reason = details.get("reason", "Personal reasons")

    if not all([start_date, end_date, num_days]):
        return (
            "I couldn't extract all required leave details. Please provide:\n"
            "- Leave type (Casual/Sick/Earned)\n"
            "- Start date (YYYY-MM-DD)\n"
            "- End date (YYYY-MM-DD)\n"
            "- Number of days\n"
            "- Reason\n\n"
            "Example: 'I want to apply for casual leave from 2025-02-15 to 2025-02-17 for 3 days due to family event'"
        )

    key = leave_type.lower().replace(" ", "_") + "_leaves"
    available = emp.get(key, 0)

    if num_days > available:
        return f"Insufficient {leave_type} balance. You have {available} days available, requested {num_days} days."

    emp[key] -= num_days

    return (
        f"Leave Application Submitted\n"
        f"Employee: {emp['name']} (ID: {emp_id})\n"
        f"Type: {leave_type}\n"
        f"From: {start_date} to {end_date} ({num_days} days)\n"
        f"Reason: {reason}\n"
        f"Remaining {leave_type}: {emp[key]} days\n\n"
        f"Your request has been forwarded to your manager for approval."
    )

def handle_salary_slip(telegram_id: int) -> tuple:
    emp_id = get_employee_id(telegram_id)
    filename = SALARY_SLIPS.get(emp_id)

    if not filename:
        return "Salary slip not found. Please contact HR.", None

    file_path = os.path.join(MEDIA_DIR, filename)

    if not os.path.exists(file_path):
        return f"Salary slip file not found.", None

    return f"Here is your salary slip for {EMPLOYEE_DATA[emp_id]['name']}:", file_path

def handle_health_insurance_video(telegram_id: int) -> tuple:
    file_path = os.path.join(MEDIA_DIR, HEALTH_INSURANCE_VIDEO)

    if not os.path.exists(file_path):
        return (
            "The health insurance claim walkthrough video is being prepared.\n\n"
            "In the meantime, here's the claim process:\n"
            "1. Download the claim form from the HR portal\n"
            "2. Fill in employee details and claim information\n"
            "3. Attach original medical bills, doctor's prescription, and discharge summary\n"
            "4. Submit to HR within 7 days of treatment\n"
            "5. Claims are processed within 15 working days",
            None
        )

    return "Here is the health insurance claim process walkthrough:", file_path

def handle_rag_query(query: str) -> str:
    from rag import query_rag
    return query_rag(query)
