"""
Sample data for demonstration and viva.

Dates are relative to the day the seed runs, so the demo data always contains
open, full, upcoming and in-progress courses regardless of when it is loaded.

Demo accounts (also listed in README.md):
    Admin   : admin / Admin@123
    Students: aarav.sharma@example.com / Student@123
              priya.verma@example.com  / Student@123
              rohan.mehta@example.com  / Student@123
"""
import os
import secrets
from datetime import date, datetime, timedelta
from decimal import Decimal

from .extensions import db
from .models import Admin, Category, Course, CourseStatus, Reservation, ReservationStatus, Student
from .services.reservation_service import generate_reservation_code, make_active_key

CATEGORIES = [
    ("Programming", "Core programming languages and problem solving."),
    ("Data Science", "Statistics, machine learning and data analysis."),
    ("Web Development", "Front-end and back-end web technologies."),
    ("Cloud Computing", "Cloud platforms, DevOps and infrastructure."),
    ("Cyber Security", "Network security, ethical hacking and cryptography."),
    ("Design", "UI/UX, graphic and product design."),
    ("Business", "Management, marketing and entrepreneurship."),
]

# (code, title, category, instructor, weeks, fee, level, seats, start_offset_days, status)
COURSES = [
    ("PY-101", "Python Programming Fundamentals", "Programming", "Dr. Neha Kapoor", 6, 2999, "Beginner", 40, 14, "Available"),
    ("JAVA-201", "Object-Oriented Programming with Java", "Programming", "Prof. Arjun Rao", 8, 3499, "Intermediate", 35, 21, "Available"),
    ("DSA-301", "Data Structures and Algorithms Mastery", "Programming", "Dr. Kavita Iyer", 12, 4999, "Advanced", 30, 28, "Available"),
    ("DS-110", "Introduction to Data Science", "Data Science", "Dr. Sameer Joshi", 6, 3999, "Beginner", 45, 10, "Available"),
    ("ML-320", "Machine Learning with Scikit-Learn", "Data Science", "Dr. Ananya Sen", 10, 5999, "Advanced", 25, 35, "Available"),
    ("WEB-120", "Full-Stack Web Development with Flask", "Web Development", "Mr. Vikram Nair", 8, 4499, "Intermediate", 30, 7, "Available"),
    ("REACT-210", "Modern Front-End with React", "Web Development", "Ms. Isha Malhotra", 6, 3799, "Intermediate", 2, 18, "Available"),
    ("AWS-150", "AWS Cloud Practitioner Essentials", "Cloud Computing", "Mr. Rahul Bose", 4, 2499, "Beginner", 50, 12, "Available"),
    ("DEVOPS-310", "DevOps with Docker and Kubernetes", "Cloud Computing", "Ms. Pooja Desai", 9, 5499, "Advanced", 20, 60, "Upcoming"),
    ("SEC-130", "Cyber Security Foundations", "Cyber Security", "Dr. Farhan Ali", 5, 2999, "Beginner", 40, 16, "Available"),
    ("ETH-330", "Ethical Hacking and Penetration Testing", "Cyber Security", "Mr. Karan Singh", 10, 6499, "Advanced", 20, 45, "Available"),
    ("UX-140", "UI/UX Design Principles", "Design", "Ms. Meera Pillai", 4, 1999, "Beginner", 30, 9, "Available"),
    ("BUS-160", "Digital Marketing Strategy", "Business", "Mr. Aditya Gupta", 3, 1499, "Beginner", 60, 5, "Available"),
    ("SE-250", "Software Engineering Practices", "Programming", "Prof. Lakshmi Menon", 8, 0, "Intermediate", 50, -7, "Available"),
]

DESCRIPTION_TEMPLATE = (
    "{title} is a structured, instructor-led programme designed for {level_lower} learners. "
    "Over {weeks} weeks you will work through live sessions, guided labs and graded assignments "
    "led by {instructor}. The course combines concept lectures with hands-on projects so that "
    "every topic is reinforced through practice, and concludes with a capstone project and a "
    "certificate of completion."
)

STUDENTS = [
    ("Aarav Sharma", "aarav.sharma@example.com", "9876543210"),
    ("Priya Verma", "priya.verma@example.com", "9812345678"),
    ("Rohan Mehta", "rohan.mehta@example.com", "9898989898"),
]

# (student index, course code, status, days ago)
RESERVATIONS = [
    (0, "PY-101", ReservationStatus.CONFIRMED, 6),
    (0, "WEB-120", ReservationStatus.PENDING, 2),
    (0, "UX-140", ReservationStatus.CANCELLED, 9),
    (1, "REACT-210", ReservationStatus.CONFIRMED, 5),
    (2, "REACT-210", ReservationStatus.CONFIRMED, 4),
    (1, "DS-110", ReservationStatus.PENDING, 1),
    (2, "SEC-130", ReservationStatus.REJECTED, 8),
    (2, "AWS-150", ReservationStatus.CONFIRMED, 3),
    (1, "SE-250", ReservationStatus.CONFIRMED, 20),
]

DEMO_PASSWORD_STUDENT = "Student@123"


def _admin_password() -> str:
    """ADMIN_PASSWORD if set; otherwise the demo password locally, or a random one online.

    A public site with no ADMIN_PASSWORD therefore has a locked admin area
    instead of a well-known password.
    """
    configured = os.getenv("ADMIN_PASSWORD")
    if configured:
        return configured
    return secrets.token_urlsafe(32) if os.getenv("FLASK_ENV") == "production" else "Admin@123"


def seed_database(force: bool = False) -> None:
    """Populate an empty database.  Does nothing if data already exists unless force=True."""
    if Category.query.first() and not force:
        return

    categories = {}
    for name, description in CATEGORIES:
        categories[name] = Category(name=name, description=description)
        db.session.add(categories[name])

    admin = Admin(username="admin", full_name="System Administrator", email="admin@edureserve.local")
    admin.set_password(_admin_password())
    db.session.add(admin)

    students = []
    for full_name, email, phone in STUDENTS:
        student = Student(full_name=full_name, email=email, phone=phone)
        student.set_password(DEMO_PASSWORD_STUDENT)
        students.append(student)
        db.session.add(student)

    today = date.today()
    courses = {}
    for idx, (code, title, cat, instructor, weeks, fee, level, seats, offset, status) in enumerate(COURSES):
        start = today + timedelta(days=offset)
        course = Course(
            course_code=code, title=title, category=categories[cat], instructor_name=instructor,
            duration_weeks=weeks, fee=Decimal(fee), level=level, max_seats=seats,
            available_seats=seats, start_date=start, end_date=start + timedelta(weeks=weeks),
            status=status, description=DESCRIPTION_TEMPLATE.format(
                title=title, level_lower=level.lower(), weeks=weeks, instructor=instructor),
            created_at=datetime.utcnow() - timedelta(days=30 - idx),
        )
        courses[code] = course
        db.session.add(course)
    db.session.flush()

    for s_idx, code, status, days_ago in RESERVATIONS:
        student, course = students[s_idx], courses[code]
        active = status in ReservationStatus.ACTIVE
        reserved_at = datetime.utcnow() - timedelta(days=days_ago, hours=s_idx)
        db.session.add(Reservation(
            reservation_code=generate_reservation_code(), student=student, course=course,
            status=status, amount=course.fee, reserved_at=reserved_at,
            active_key=make_active_key(student.student_id, course.course_id) if active else None,
            cancelled_at=None if active else reserved_at + timedelta(days=1),
            admin_remarks="Prerequisites not met." if status == ReservationStatus.REJECTED else None,
        ))
        if active:
            course.available_seats -= 1

    for course in courses.values():
        if course.status != CourseStatus.UPCOMING:
            course.status = CourseStatus.FULL if course.available_seats == 0 else CourseStatus.AVAILABLE
    db.session.commit()
