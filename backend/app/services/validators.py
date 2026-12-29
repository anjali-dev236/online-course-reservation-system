"""
Pure input-validation functions.

Each validator returns a list of human-readable error messages; an empty list
means the input is valid.  Keeping them free of Flask/database dependencies
makes them easy to unit test (see tests/unit/test_validators.py).
"""
import re
from datetime import date
from decimal import Decimal, InvalidOperation

from ..models import CourseLevel, CourseStatus

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]*$")
PHONE_RE = re.compile(r"^[6-9]\d{9}$")  # 10-digit Indian mobile number
COURSE_CODE_RE = re.compile(r"^[A-Z]{2,6}-?\d{2,4}$")
SPECIAL_CHARS = "!@#$%^&*()-_=+[]{};:'\",.<>/?\\|`~"

PASSWORD_MIN, PASSWORD_MAX = 8, 64
NAME_MIN, NAME_MAX = 3, 100
SEATS_MIN, SEATS_MAX = 1, 500


def validate_password(password: str) -> list[str]:
    """Password policy: 8-64 chars with upper, lower, digit and special char."""
    errors = []
    if password is None:
        password = ""
    if len(password) < PASSWORD_MIN:
        errors.append(f"Password must be at least {PASSWORD_MIN} characters long.")
    if len(password) > PASSWORD_MAX:
        errors.append(f"Password must not exceed {PASSWORD_MAX} characters.")
    if not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter.")
    if not any(c.islower() for c in password):
        errors.append("Password must contain at least one lowercase letter.")
    if not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one digit.")
    if not any(c in SPECIAL_CHARS for c in password):
        errors.append("Password must contain at least one special character.")
    return errors


def validate_email(email: str) -> list[str]:
    email = (email or "").strip()
    if not email:
        return ["Email address is required."]
    if len(email) > 120 or not EMAIL_RE.match(email):
        return ["Please enter a valid email address."]
    return []


def validate_full_name(name: str) -> list[str]:
    name = (name or "").strip()
    if not name:
        return ["Full name is required."]
    if len(name) < NAME_MIN or len(name) > NAME_MAX:
        return [f"Full name must be between {NAME_MIN} and {NAME_MAX} characters."]
    if not NAME_RE.match(name):
        return ["Full name may contain only letters, spaces, dots, hyphens and apostrophes."]
    return []


def validate_phone(phone: str) -> list[str]:
    phone = (phone or "").strip()
    if phone and not PHONE_RE.match(phone):
        return ["Phone number must be a valid 10-digit mobile number."]
    return []


def validate_registration(data: dict) -> list[str]:
    """Validate the complete student registration form."""
    errors = []
    errors += validate_full_name(data.get("full_name"))
    errors += validate_email(data.get("email"))
    errors += validate_phone(data.get("phone"))
    errors += validate_password(data.get("password"))
    if data.get("password") != data.get("confirm_password"):
        errors.append("Password and confirm password do not match.")
    return errors


def _parse_date(value):
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat((value or "").strip())
    except ValueError:
        return None


def _parse_int(value):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def validate_course(data: dict, *, booked_seats: int = 0) -> tuple[list[str], dict]:
    """Validate the admin course form.

    Returns ``(errors, cleaned)`` where ``cleaned`` contains typed values ready
    to be written to the Course model.  ``booked_seats`` is the number of seats
    already held by active reservations (used when editing a course).
    """
    errors, cleaned = [], {}

    code = (data.get("course_code") or "").strip().upper()
    if not COURSE_CODE_RE.match(code):
        errors.append("Course code must look like 'CS-101' (2-6 letters, optional hyphen, 2-4 digits).")
    cleaned["course_code"] = code

    title = (data.get("title") or "").strip()
    if not 3 <= len(title) <= 150:
        errors.append("Course name must be between 3 and 150 characters.")
    cleaned["title"] = title

    description = (data.get("description") or "").strip()
    if len(description) < 20:
        errors.append("Course description must be at least 20 characters.")
    cleaned["description"] = description

    instructor = (data.get("instructor_name") or "").strip()
    if validate_full_name(instructor):
        errors.append("Instructor name is required and may contain only letters.")
    cleaned["instructor_name"] = instructor

    category_id = _parse_int(data.get("category_id"))
    if not category_id:
        errors.append("Please select a course category.")
    cleaned["category_id"] = category_id

    duration = _parse_int(data.get("duration_weeks"))
    if duration is None or not 1 <= duration <= 52:
        errors.append("Duration must be between 1 and 52 weeks.")
    cleaned["duration_weeks"] = duration

    try:
        fee = Decimal(str(data.get("fee", "")).strip())
        if fee < 0 or fee > Decimal("999999.99"):
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        errors.append("Fee must be a non-negative amount (max 999999.99).")
        fee = None
    cleaned["fee"] = fee

    level = data.get("level")
    if level not in CourseLevel.ALL:
        errors.append("Level must be Beginner, Intermediate or Advanced.")
    cleaned["level"] = level

    max_seats = _parse_int(data.get("max_seats"))
    if max_seats is None or not SEATS_MIN <= max_seats <= SEATS_MAX:
        errors.append(f"Maximum seats must be between {SEATS_MIN} and {SEATS_MAX}.")
    elif max_seats < booked_seats:
        errors.append(
            f"Maximum seats cannot be lower than the {booked_seats} seats already reserved."
        )
    cleaned["max_seats"] = max_seats

    start, end = _parse_date(data.get("start_date")), _parse_date(data.get("end_date"))
    if not start:
        errors.append("A valid start date is required.")
    if not end:
        errors.append("A valid end date is required.")
    if start and end and end < start:
        errors.append("End date cannot be before the start date.")
    cleaned["start_date"], cleaned["end_date"] = start, end

    status = data.get("status") or CourseStatus.AVAILABLE
    if status not in (CourseStatus.AVAILABLE, CourseStatus.UPCOMING):
        errors.append("Status must be Available or Upcoming (Full is set automatically).")
    cleaned["status"] = status

    return errors, cleaned
