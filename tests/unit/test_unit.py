"""
Exercise 6 - UNIT TESTS.

Each test exercises ONE function of the service/validation layer in
isolation.  Test IDs (UT-xx) match the unit test case table in
documentation/Exercise_6_Unit_and_Integration_Testing.md.
"""
from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import Course, CourseStatus, Reservation, ReservationStatus, Student
from app.services import (AuthenticationError, CourseFullError, CourseNotReservableError,
                          DuplicateReservationError, InvalidStateError, NotFoundError,
                          ValidationError)
from app.services.auth_service import authenticate_admin, authenticate_student, register_student
from app.services.course_service import compute_status, create_course, search_courses
from app.services.reservation_service import cancel_reservation, reserve_course
from app.services.validators import validate_password
from conftest import make_course, make_student, valid_course_form, valid_registration

pytestmark = pytest.mark.unit


# ---------------------------------------------------- Student registration --
def test_ut01_register_valid_student(app):
    student = register_student(valid_registration())
    assert student.student_id is not None
    assert Student.query.filter_by(email="aarav@example.com").count() == 1


def test_ut02_register_duplicate_email_rejected(app):
    register_student(valid_registration())
    with pytest.raises(ValidationError, match="already exists"):
        register_student(valid_registration(full_name="Another Person"))


def test_ut03_register_invalid_email_rejected(app):
    with pytest.raises(ValidationError, match="valid email"):
        register_student(valid_registration(email="aarav.example.com"))


def test_ut04_register_password_mismatch_rejected(app):
    with pytest.raises(ValidationError, match="do not match"):
        register_student(valid_registration(confirm_password="Different@123"))


def test_ut05_password_is_stored_hashed(app):
    student = register_student(valid_registration())
    assert student.password_hash != "Secure@123"
    assert student.password_hash.startswith("pbkdf2:sha256")
    assert student.check_password("Secure@123")


# ------------------------------------------------------------ Student login --
def test_ut06_login_valid_credentials(app):
    make_student()
    student = authenticate_student("student@test.com", "Student@123")
    assert student.email == "student@test.com"
    assert student.last_login is not None


def test_ut07_login_wrong_password(app):
    make_student()
    with pytest.raises(AuthenticationError, match="Invalid email or password"):
        authenticate_student("student@test.com", "Wrong@123")


def test_ut08_login_unregistered_email(app):
    with pytest.raises(AuthenticationError, match="Invalid email or password"):
        authenticate_student("nobody@test.com", "Student@123")


def test_ut09_login_deactivated_account(app):
    make_student(active=False)
    with pytest.raises(AuthenticationError, match="deactivated"):
        authenticate_student("student@test.com", "Student@123")


def test_ut10_login_email_case_insensitive(app):
    make_student()
    assert authenticate_student("  STUDENT@Test.com ", "Student@123").email == "student@test.com"


# ------------------------------------------------------ Password validation --
def test_ut11_password_strong_accepted():
    assert validate_password("Secure@123") == []


def test_ut12_password_too_short_rejected():
    errors = validate_password("Ab@1xyz")  # 7 characters
    assert any("at least 8" in e for e in errors)


@pytest.mark.parametrize("password, missing", [
    ("secure@123", "uppercase"),
    ("SECURE@123", "lowercase"),
    ("Secure@abc", "digit"),
    ("Secure1234", "special"),
])
def test_ut13_password_missing_character_class(password, missing):
    assert any(missing in e for e in validate_password(password))


# ---------------------------------------------------------- Course creation --
def test_ut14_create_course_valid(app):
    course = create_course(valid_course_form())
    assert course.course_id is not None
    assert course.available_seats == course.max_seats == 25
    assert course.status == CourseStatus.AVAILABLE


def test_ut15_create_course_end_before_start_rejected(app):
    form = valid_course_form(end_date=(date.today() + timedelta(days=1)).isoformat())
    with pytest.raises(ValidationError, match="End date cannot be before"):
        create_course(form)


def test_ut16_create_course_duplicate_code_rejected(app):
    create_course(valid_course_form())
    with pytest.raises(ValidationError, match="already in use"):
        create_course(valid_course_form(title="Another title"))


def test_ut17_create_course_invalid_seats_rejected(app):
    with pytest.raises(ValidationError, match="Maximum seats"):
        create_course(valid_course_form(max_seats="0"))


# ---------------------------------------------------------- Course searching --
def test_ut18_search_by_course_name(app):
    make_course("PY-101", "Python Programming")
    make_course("UX-140", "UI/UX Design Principles", category_id=3)
    results = search_courses(q="python").all()
    assert [c.course_code for c in results] == ["PY-101"]


def test_ut19_search_by_category_name(app):
    make_course("PY-101", "Python Programming")
    make_course("UX-140", "UI/UX Design Principles", category_id=3)
    assert [c.course_code for c in search_courses(q="design").all()] == ["UX-140"]


def test_ut20_filter_by_level_and_duration(app):
    make_course("PY-101", level="Beginner", weeks=4)
    make_course("DSA-301", "Algorithms", level="Advanced", weeks=12)
    make_course("JAVA-201", "Java", level="Advanced", weeks=6)
    results = search_courses(level="Advanced", duration="long").all()
    assert [c.course_code for c in results] == ["DSA-301"]


def test_ut21_search_no_match_returns_empty(app):
    make_course()
    assert search_courses(q="quantum").all() == []


# ------------------------------------------------------ Course availability --
def test_ut22_status_full_when_no_seats(app):
    course = make_course(seats=5, available=0)
    assert compute_status(course) == CourseStatus.FULL


def test_ut23_status_upcoming_is_preserved(app):
    course = make_course(seats=5, available=0, status="Upcoming")
    assert compute_status(course) == CourseStatus.UPCOMING


# ------------------------------------------------------- Course reservation --
def test_ut24_reserve_available_course(app):
    student, course = make_student(), make_course(seats=10)
    reservation = reserve_course(student.student_id, course.course_id)
    assert reservation.status == ReservationStatus.PENDING
    assert reservation.reservation_code.startswith("RSV-")
    assert db.session.get(Course, course.course_id).available_seats == 9


def test_ut25_reserve_upcoming_course_rejected(app):
    student, course = make_student(), make_course(status="Upcoming")
    with pytest.raises(CourseNotReservableError):
        reserve_course(student.student_id, course.course_id)


def test_ut26_reserve_nonexistent_course(app):
    student = make_student()
    with pytest.raises(NotFoundError):
        reserve_course(student.student_id, 9999)


# --------------------------------------------- Duplicate reservation prevention --
def test_ut27_duplicate_reservation_prevented(app):
    student, course = make_student(), make_course(seats=10)
    reserve_course(student.student_id, course.course_id)
    with pytest.raises(DuplicateReservationError):
        reserve_course(student.student_id, course.course_id)
    assert db.session.get(Course, course.course_id).available_seats == 9  # only one seat taken


# ------------------------------------------------------ Seat availability update --
def test_ut28_last_seat_sets_course_full(app):
    student, course = make_student(), make_course(seats=1)
    reserve_course(student.student_id, course.course_id)
    course = db.session.get(Course, course.course_id)
    assert course.available_seats == 0
    assert course.status == CourseStatus.FULL


def test_ut29_full_course_rejects_reservation(app):
    student, course = make_student(), make_course(seats=3, available=0)
    with pytest.raises(CourseFullError):
        reserve_course(student.student_id, course.course_id)
    assert Reservation.query.count() == 0


# --------------------------------------------------- Reservation cancellation --
def test_ut30_cancel_restores_seat(app):
    student, course = make_student(), make_course(seats=1)
    reservation = reserve_course(student.student_id, course.course_id)
    cancel_reservation(reservation.reservation_id, student.student_id)
    course = db.session.get(Course, course.course_id)
    assert reservation.status == ReservationStatus.CANCELLED
    assert reservation.active_key is None
    assert course.available_seats == 1
    assert course.status == CourseStatus.AVAILABLE


def test_ut31_cancel_twice_rejected(app):
    student, course = make_student(), make_course()
    reservation = reserve_course(student.student_id, course.course_id)
    cancel_reservation(reservation.reservation_id, student.student_id)
    with pytest.raises(InvalidStateError):
        cancel_reservation(reservation.reservation_id, student.student_id)


def test_ut32_cancel_other_students_reservation_rejected(app):
    owner, other = make_student(), make_student(email="other@test.com")
    course = make_course()
    reservation = reserve_course(owner.student_id, course.course_id)
    with pytest.raises(NotFoundError):
        cancel_reservation(reservation.reservation_id, other.student_id)


def test_ut33_rebook_after_cancellation_allowed(app):
    student, course = make_student(), make_course()
    first = reserve_course(student.student_id, course.course_id)
    cancel_reservation(first.reservation_id, student.student_id)
    second = reserve_course(student.student_id, course.course_id)
    assert second.reservation_id != first.reservation_id
    assert Reservation.query.filter_by(student_id=student.student_id).count() == 2


# ------------------------------------------------------- Admin authentication --
def test_ut34_admin_login_valid(app):
    assert authenticate_admin("admin", "Admin@123").username == "admin"


def test_ut35_admin_login_invalid_password(app):
    with pytest.raises(AuthenticationError, match="Invalid administrator credentials"):
        authenticate_admin("admin", "admin123")


def test_ut36_admin_login_empty_fields(app):
    with pytest.raises(AuthenticationError, match="required"):
        authenticate_admin("", "")
