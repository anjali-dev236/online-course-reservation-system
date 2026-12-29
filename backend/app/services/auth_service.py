"""Student registration and student/admin authentication."""
from datetime import datetime

from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Admin, Student
from . import AuthenticationError, ValidationError
from .validators import validate_full_name, validate_password, validate_phone, validate_registration

INVALID_LOGIN_MSG = "Invalid email or password."


def register_student(data: dict) -> Student:
    """Create a new student account after validating the form data.

    Raises ValidationError if any field is invalid or the e-mail is taken.
    """
    errors = validate_registration(data)
    email = (data.get("email") or "").strip().lower()
    if not errors and Student.query.filter_by(email=email).first():
        errors.append("An account with this email already exists.")
    if errors:
        raise ValidationError(errors)

    student = Student(
        full_name=data["full_name"].strip(),
        email=email,
        phone=(data.get("phone") or "").strip() or None,
    )
    student.set_password(data["password"])
    db.session.add(student)
    try:
        db.session.commit()
    except IntegrityError:  # race: same e-mail registered concurrently
        db.session.rollback()
        raise ValidationError("An account with this email already exists.")
    return student


def authenticate_student(email: str, password: str) -> Student:
    """Return the student if credentials are valid, else raise AuthenticationError."""
    email = (email or "").strip().lower()
    if not email or not password:
        raise AuthenticationError("Email and password are required.")
    student = Student.query.filter_by(email=email).first()
    # Same generic message for unknown e-mail and wrong password (no user enumeration)
    if student is None or not student.check_password(password):
        raise AuthenticationError(INVALID_LOGIN_MSG)
    if not student.is_active:
        raise AuthenticationError("This account has been deactivated. Please contact the administrator.")
    student.last_login = datetime.utcnow()
    db.session.commit()
    return student


def authenticate_admin(username: str, password: str) -> Admin:
    username = (username or "").strip()
    if not username or not password:
        raise AuthenticationError("Username and password are required.")
    admin = Admin.query.filter_by(username=username).first()
    if admin is None or not admin.check_password(password):
        raise AuthenticationError("Invalid administrator credentials.")
    admin.last_login = datetime.utcnow()
    db.session.commit()
    return admin


def update_profile(student: Student, data: dict) -> Student:
    errors = validate_full_name(data.get("full_name")) + validate_phone(data.get("phone"))
    if errors:
        raise ValidationError(errors)
    student.full_name = data["full_name"].strip()
    student.phone = (data.get("phone") or "").strip() or None
    db.session.commit()
    return student


def change_password(student: Student, current: str, new: str, confirm: str) -> None:
    if not student.check_password(current or ""):
        raise ValidationError("Current password is incorrect.")
    errors = validate_password(new)
    if new != confirm:
        errors.append("New password and confirmation do not match.")
    if errors:
        raise ValidationError(errors)
    student.set_password(new)
    db.session.commit()
