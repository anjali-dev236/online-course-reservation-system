"""
ORM models for the Online Course Reservation System.

The five tables (categories, students, admins, courses, reservations) are in
Third Normal Form.  Integrity rules enforced at database level:

* Unique e-mail per student, unique username/e-mail per admin.
* Unique course code and unique reservation code.
* ``available_seats`` is always between 0 and ``max_seats`` (CHECK).
* ``end_date >= start_date`` and ``fee >= 0`` (CHECK).
* A student may hold at most ONE active (Pending / Confirmed) reservation for
  the same course.  This is enforced by the UNIQUE column ``active_key`` which
  holds "<student_id>:<course_id>" while the reservation is active and NULL
  once it is cancelled or rejected (NULLs never collide in a UNIQUE index),
  so reservation history is preserved while duplicates are impossible.
"""
from datetime import date, datetime

from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


class CourseLevel:
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"
    ALL = (BEGINNER, INTERMEDIATE, ADVANCED)


class CourseStatus:
    AVAILABLE = "Available"
    FULL = "Full"
    UPCOMING = "Upcoming"
    ALL = (AVAILABLE, FULL, UPCOMING)


class ReservationStatus:
    PENDING = "Pending"
    CONFIRMED = "Confirmed"
    CANCELLED = "Cancelled"
    REJECTED = "Rejected"
    ALL = (PENDING, CONFIRMED, CANCELLED, REJECTED)
    ACTIVE = (PENDING, CONFIRMED)  # statuses that occupy a seat


class PasswordMixin:
    """Password hashing helpers (PBKDF2-SHA256 with random salt via Werkzeug)."""

    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password, method="pbkdf2:sha256")

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)


class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(60), nullable=False, unique=True)
    description = db.Column(db.String(255))

    courses = db.relationship("Course", back_populates="category", lazy="select")

    def __repr__(self):
        return f"<Category {self.name}>"


class Student(PasswordMixin, db.Model):
    __tablename__ = "students"

    student_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    phone = db.Column(db.String(15))
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    reservations = db.relationship(
        "Reservation", back_populates="student", lazy="dynamic",
        cascade="all, delete-orphan",
    )

    @property
    def initials(self) -> str:
        parts = [p for p in self.full_name.split() if p]
        return "".join(p[0] for p in parts[:2]).upper() or "S"

    @property
    def active_reservation_count(self) -> int:
        return self.reservations.filter(Reservation.status.in_(ReservationStatus.ACTIVE)).count()

    def __repr__(self):
        return f"<Student {self.email}>"


class Admin(PasswordMixin, db.Model):
    __tablename__ = "admins"

    admin_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    @property
    def initials(self) -> str:
        parts = [p for p in self.full_name.split() if p]
        return "".join(p[0] for p in parts[:2]).upper() or "A"

    def __repr__(self):
        return f"<Admin {self.username}>"


class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = (
        db.CheckConstraint("max_seats > 0", name="chk_course_max_seats"),
        db.CheckConstraint(
            "available_seats >= 0 AND available_seats <= max_seats",
            name="chk_course_available_seats",
        ),
        db.CheckConstraint("fee >= 0", name="chk_course_fee"),
        db.CheckConstraint("end_date >= start_date", name="chk_course_dates"),
        db.CheckConstraint("duration_weeks > 0", name="chk_course_duration"),
        db.Index("idx_course_level", "level"),
        db.Index("idx_course_status", "status"),
    )

    course_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    course_code = db.Column(db.String(20), nullable=False, unique=True)
    title = db.Column(db.String(150), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    instructor_name = db.Column(db.String(100), nullable=False)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.category_id", ondelete="RESTRICT"),
        nullable=False, index=True,
    )
    duration_weeks = db.Column(db.Integer, nullable=False)
    fee = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    level = db.Column(
        db.Enum(*CourseLevel.ALL, name="course_level"), nullable=False,
        default=CourseLevel.BEGINNER,
    )
    max_seats = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(
        db.Enum(*CourseStatus.ALL, name="course_status"), nullable=False,
        default=CourseStatus.AVAILABLE,
    )
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow,
    )

    category = db.relationship("Category", back_populates="courses")
    reservations = db.relationship(
        "Reservation", back_populates="course", lazy="dynamic",
        cascade="all, delete-orphan",
    )

    # ---- derived values used by templates and services -------------------
    @property
    def booked_seats(self) -> int:
        return self.max_seats - self.available_seats

    @property
    def occupancy_percent(self) -> int:
        if not self.max_seats:
            return 0
        return round(self.booked_seats * 100 / self.max_seats)

    @property
    def has_ended(self) -> bool:
        return self.end_date < date.today()

    @property
    def is_reservable(self) -> bool:
        return (
            self.status == CourseStatus.AVAILABLE
            and self.available_seats > 0
            and not self.has_ended
        )

    def __repr__(self):
        return f"<Course {self.course_code}>"


class Reservation(db.Model):
    __tablename__ = "reservations"
    __table_args__ = (
        db.Index("idx_reservation_student", "student_id"),
        db.Index("idx_reservation_course", "course_id"),
        db.Index("idx_reservation_status", "status"),
    )

    reservation_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    reservation_code = db.Column(db.String(24), nullable=False, unique=True)
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.student_id", ondelete="CASCADE"), nullable=False,
    )
    course_id = db.Column(
        db.Integer, db.ForeignKey("courses.course_id", ondelete="CASCADE"), nullable=False,
    )
    status = db.Column(
        db.Enum(*ReservationStatus.ALL, name="reservation_status"), nullable=False,
        default=ReservationStatus.PENDING,
    )
    # "<student_id>:<course_id>" while active, NULL otherwise -> UNIQUE prevents duplicates
    active_key = db.Column(db.String(40), unique=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    reserved_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow,
    )
    cancelled_at = db.Column(db.DateTime)
    admin_remarks = db.Column(db.String(255))

    student = db.relationship("Student", back_populates="reservations")
    course = db.relationship("Course", back_populates="reservations")

    @property
    def is_active(self) -> bool:
        return self.status in ReservationStatus.ACTIVE

    def __repr__(self):
        return f"<Reservation {self.reservation_code} {self.status}>"
