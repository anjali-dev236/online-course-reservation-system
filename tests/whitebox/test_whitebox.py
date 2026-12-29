"""
Exercise 7A - WHITE-BOX TESTING.

Tests are derived from the internal structure of the code:

  WB-S  Statement coverage  -> validators.validate_full_name
  WB-B  Branch coverage     -> reservation_service.cancel_reservation
  WB-C  Condition coverage  -> models.Course.is_reservable (A and B and C)
  WB-P  Path coverage       -> reservation_service.reserve_course (V(G) = 7)
  WB-L  Loop testing        -> validators.validate_password (character loop)
                               report_service.category_report (category loop)
"""
from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import Category, Course, ReservationStatus
from app.services import (CourseFullError, CourseNotReservableError, DuplicateReservationError,
                          InvalidStateError, NotFoundError)
from app.services import reservation_service
from app.services.reservation_service import cancel_reservation, reserve_course
from app.services.report_service import category_report
from app.services.validators import validate_full_name, validate_password
from conftest import make_course, make_student

pytestmark = pytest.mark.whitebox


# =================================================== 1. STATEMENT COVERAGE ==
# validate_full_name (validators.py lines 55-62) has 8 executable statements S1..S8;
# the four inputs below together execute every one of them (100 % statement coverage).
@pytest.mark.parametrize("tc, name, expected", [
    ("WB-S1", "", ["Full name is required."]),                                  # S1,S2,S3
    ("WB-S2", "Al", ["Full name must be between 3 and 100 characters."]),      # S1,S2,S4,S5
    ("WB-S3", "R2D2 Robot", ["Full name may contain only letters, spaces, dots, hyphens and apostrophes."]),  # S1,S2,S4,S6,S7
    ("WB-S4", "Priya Verma", []),                                              # S1,S2,S4,S6,S8
])
def test_statement_coverage_validate_full_name(tc, name, expected):
    assert validate_full_name(name) == expected


# ====================================================== 2. BRANCH COVERAGE ==
# cancel_reservation has 3 decisions (D1 not-found/ownership, D2 not active,
# D3 started) -> 6 branch outcomes; WB-B1..WB-B4 cover every True/False edge.
class TestBranchCoverageCancel:
    def _reserve(self, start_offset=10):
        student = make_student()
        course = make_course(start_offset=start_offset)
        return student, course, reserve_course(student.student_id, course.course_id)

    def test_wb_b1_d1_true_reservation_missing(self, app):
        student = make_student()
        with pytest.raises(NotFoundError):
            cancel_reservation(424242, student.student_id)

    def test_wb_b2_d1_false_d2_true_already_cancelled(self, app):
        student, _, reservation = self._reserve()
        cancel_reservation(reservation.reservation_id, student.student_id)
        with pytest.raises(InvalidStateError):
            cancel_reservation(reservation.reservation_id, student.student_id)

    def test_wb_b3_d2_false_d3_true_course_started(self, app):
        student, _, reservation = self._reserve(start_offset=0)  # starts today
        with pytest.raises(InvalidStateError, match="before the course start date"):
            cancel_reservation(reservation.reservation_id, student.student_id)

    def test_wb_b4_d3_false_successful_cancel(self, app):
        student, course, reservation = self._reserve(start_offset=1)
        result = cancel_reservation(reservation.reservation_id, student.student_id)
        assert result.status == ReservationStatus.CANCELLED


# =================================================== 3. CONDITION COVERAGE ==
# is_reservable = (A) status == Available  and  (B) available_seats > 0  and  (C) not has_ended
@pytest.mark.parametrize("tc, status, available, end_offset_days, expected", [
    ("WB-C1", "Available", 5, 30, True),    # A=T B=T C=T
    ("WB-C2", "Upcoming", 5, 30, False),    # A=F
    ("WB-C3", "Available", 0, 30, False),   # A=T B=F
    ("WB-C4", "Available", 5, -1, False),   # A=T B=T C=F (course ended yesterday)
])
def test_condition_coverage_is_reservable(app, tc, status, available, end_offset_days, expected):
    course = Course(status=status, available_seats=available, max_seats=10,
                    end_date=date.today() + timedelta(days=end_offset_days))
    assert course.is_reservable is expected


# ======================================================== 4. PATH COVERAGE ==
# reserve_course: 6 decisions -> cyclomatic complexity V(G) = 6 + 1 = 7 independent paths.
class TestPathCoverageReserve:
    def test_wb_p1_course_not_found(self, app):
        with pytest.raises(NotFoundError):
            reserve_course(make_student().student_id, 777)

    def test_wb_p2_course_upcoming(self, app):
        course = make_course(status="Upcoming")
        with pytest.raises(CourseNotReservableError, match="not opened"):
            reserve_course(make_student().student_id, course.course_id)

    def test_wb_p3_course_ended(self, app):
        course = make_course(start_offset=-60, weeks=4)  # ended ~32 days ago
        with pytest.raises(CourseNotReservableError, match="already ended"):
            reserve_course(make_student().student_id, course.course_id)

    def test_wb_p4_duplicate_detected_by_check(self, app):
        student, course = make_student(), make_course()
        reserve_course(student.student_id, course.course_id)
        with pytest.raises(DuplicateReservationError):
            reserve_course(student.student_id, course.course_id)

    def test_wb_p5_no_seats_rowcount_zero(self, app):
        course = make_course(seats=2, available=0)
        with pytest.raises(CourseFullError):
            reserve_course(make_student().student_id, course.course_id)

    def test_wb_p6_duplicate_caught_by_unique_constraint(self, app, monkeypatch):
        """Simulates a race in which the friendly duplicate check is bypassed:
        the UNIQUE active_key constraint must still reject the second row and
        the seat decrement must be rolled back."""
        student, course = make_student(), make_course(seats=5)
        reserve_course(student.student_id, course.course_id)
        monkeypatch.setattr(reservation_service, "has_active_reservation", lambda *a: False)
        with pytest.raises(DuplicateReservationError):
            reserve_course(student.student_id, course.course_id)
        db.session.expire_all()
        assert db.session.get(Course, course.course_id).available_seats == 4

    def test_wb_p7_successful_reservation(self, app):
        course = make_course(seats=5)
        reservation = reserve_course(make_student().student_id, course.course_id)
        assert reservation.status == ReservationStatus.PENDING


# ======================================================== 5. LOOP TESTING ==
# (a) Simple loop: validate_password iterates over every character of the input
#     (any(... for c in password)).  Loop executed 0, 1, 2, typical, max-1, max, max+1 times.
@pytest.mark.parametrize("tc, length, expect_length_error", [
    ("WB-L1", 0, True),     # skip loop entirely
    ("WB-L2", 1, True),     # one pass
    ("WB-L3", 2, True),     # two passes
    ("WB-L4", 12, False),   # typical number of passes
    ("WB-L5", 63, False),   # max - 1
    ("WB-L6", 64, False),   # max
    ("WB-L7", 65, True),    # max + 1
])
def test_loop_validate_password(tc, length, expect_length_error):
    base = "Aa1@"
    password = (base * 20)[:length]
    errors = validate_password(password)
    has_length_error = any("at least 8" in e or "must not exceed" in e for e in errors)
    assert has_length_error is expect_length_error


# (b) category_report loops over categories: zero, one and many iterations.
def test_wb_l8_category_loop_zero_iterations(app):
    Category.query.delete()
    db.session.commit()
    assert category_report() == []


def test_wb_l9_category_loop_one_iteration(app):
    Category.query.filter(Category.category_id != 1).delete()
    db.session.commit()
    make_course(seats=10, available=4)
    assert category_report() == [{"name": "Programming", "courses": 1, "max_seats": 10,
                                  "booked": 6, "utilisation": 60}]


def test_wb_l10_category_loop_many_iterations(app):
    make_course("PY-101", seats=10, available=5)
    make_course("UX-140", "Design", category_id=3, seats=20, available=20)
    report = {row["name"]: row for row in category_report()}
    assert len(report) == 3
    assert report["Programming"]["utilisation"] == 50
    assert report["Data Science"]["courses"] == 0 and report["Design"]["booked"] == 0
