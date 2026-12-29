"""
Shared pytest fixtures.

Every test gets a brand-new Flask app bound to an in-memory SQLite database
(TestingConfig), so tests are isolated and need no MySQL server.  The same
SQLAlchemy models and services are used as in production.
"""
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.models import Admin, Category, Course, Student  # noqa: E402

STUDENT_PASSWORD = "Student@123"
ADMIN_PASSWORD = "Admin@123"


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        _base_data()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _base_data():
    db.session.add_all([
        Category(category_id=1, name="Programming"),
        Category(category_id=2, name="Data Science"),
        Category(category_id=3, name="Design"),
    ])
    admin = Admin(username="admin", full_name="Test Admin", email="admin@test.local")
    admin.set_password(ADMIN_PASSWORD)
    db.session.add(admin)
    db.session.commit()


# ----------------------------------------------------------------- factories --
def make_student(email="student@test.com", name="Test Student", active=True) -> Student:
    student = Student(full_name=name, email=email, phone="9876543210", is_active=active)
    student.set_password(STUDENT_PASSWORD)
    db.session.add(student)
    db.session.commit()
    return student


def make_course(code="PY-101", title="Python Programming", seats=10, available=None,
                category_id=1, level="Beginner", weeks=6, fee="2999.00",
                start_offset=14, status="Available", instructor="Dr. Neha Kapoor") -> Course:
    start = date.today() + timedelta(days=start_offset)
    available = seats if available is None else available
    course = Course(
        course_code=code, title=title, description="A comprehensive course description for testing.",
        instructor_name=instructor, category_id=category_id, duration_weeks=weeks,
        fee=Decimal(fee), level=level, max_seats=seats, available_seats=available,
        start_date=start, end_date=start + timedelta(weeks=weeks),
        status="Full" if available == 0 and status == "Available" else status,
    )
    db.session.add(course)
    db.session.commit()
    return course


def valid_course_form(**overrides) -> dict:
    start = date.today() + timedelta(days=30)
    form = {
        "course_code": "ML-320", "title": "Machine Learning Basics",
        "description": "Learn supervised and unsupervised learning with Python.",
        "instructor_name": "Dr. Ananya Sen", "category_id": "2", "duration_weeks": "8",
        "fee": "4999", "level": "Intermediate", "max_seats": "25",
        "start_date": start.isoformat(), "end_date": (start + timedelta(weeks=8)).isoformat(),
        "status": "Available",
    }
    form.update(overrides)
    return form


def valid_registration(**overrides) -> dict:
    form = {"full_name": "Aarav Sharma", "email": "aarav@example.com", "phone": "9876543210",
            "password": "Secure@123", "confirm_password": "Secure@123"}
    form.update(overrides)
    return form


def login_student(client, email="student@test.com", password=STUDENT_PASSWORD):
    return client.post("/login", data={"email": email, "password": password})


def login_admin(client, username="admin", password=ADMIN_PASSWORD):
    return client.post("/admin/login", data={"username": username, "password": password})
