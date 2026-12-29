"""
Exercise 7B - BLACK-BOX TESTING.

Tests are derived only from the specification (SRS), not from the code:

  BB-EP  Equivalence partitioning  (registration fields, seat capacity)
  BB-BV  Boundary value analysis   (password length, name length, seats, cancellation date)
  BB-DT  Decision table            (reservation rules)
  BB-ST  State transition          (reservation life-cycle)
  BB-EG  Error guessing            (malicious / unexpected inputs)
"""
from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import Course, Reservation, ReservationStatus
from app.services import InvalidStateError, ServiceError
from app.services.reservation_service import (approve_reservation, cancel_reservation,
                                              reject_reservation, reserve_course)
from app.services.validators import (validate_course, validate_email, validate_full_name,
                                     validate_password, validate_phone)
from conftest import login_student, make_course, make_student, valid_course_form

pytestmark = pytest.mark.blackbox


# ============================================ 1. EQUIVALENCE PARTITIONING ==
@pytest.mark.parametrize("tc, email, valid", [
    ("BB-EP1", "student@example.com", True),    # valid class
    ("BB-EP2", "student.example.com", False),   # missing '@'
    ("BB-EP3", "student@example", False),       # missing top-level domain
    ("BB-EP4", "", False),                      # empty
])
def test_ep_email(tc, email, valid):
    assert (validate_email(email) == []) is valid


@pytest.mark.parametrize("tc, phone, valid", [
    ("BB-EP5", "9876543210", True),     # valid 10-digit mobile
    ("BB-EP6", "", True),               # optional field left blank
    ("BB-EP7", "98765", False),         # too few digits
    ("BB-EP8", "98765abcde", False),    # non-numeric
    ("BB-EP9", "1234567890", False),    # invalid leading digit
])
def test_ep_phone(tc, phone, valid):
    assert (validate_phone(phone) == []) is valid


@pytest.mark.parametrize("tc, seats, valid", [
    ("BB-EP10", "40", True),     # valid partition 1..500
    ("BB-EP11", "-5", False),    # below range
    ("BB-EP12", "900", False),   # above range
    ("BB-EP13", "abc", False),   # non-numeric
])
def test_ep_max_seats(tc, seats, valid):
    errors, _ = validate_course(valid_course_form(max_seats=seats))
    assert (not any("Maximum seats" in e for e in errors)) is valid


# ============================================ 2. BOUNDARY VALUE ANALYSIS ==
@pytest.mark.parametrize("tc, length, valid", [
    ("BB-BV1", 7, False), ("BB-BV2", 8, True), ("BB-BV3", 9, True),
    ("BB-BV4", 63, True), ("BB-BV5", 64, True), ("BB-BV6", 65, False),
])
def test_bva_password_length(tc, length, valid):
    password = ("Aa1@" * 20)[:length]
    assert (validate_password(password) == []) is valid


@pytest.mark.parametrize("tc, length, valid", [
    ("BB-BV7", 2, False), ("BB-BV8", 3, True), ("BB-BV9", 4, True),
    ("BB-BV10", 99, True), ("BB-BV11", 100, True), ("BB-BV12", 101, False),
])
def test_bva_full_name_length(tc, length, valid):
    assert (validate_full_name("A" * length) == []) is valid


@pytest.mark.parametrize("tc, seats, valid", [
    ("BB-BV13", "0", False), ("BB-BV14", "1", True), ("BB-BV15", "2", True),
    ("BB-BV16", "499", True), ("BB-BV17", "500", True), ("BB-BV18", "501", False),
])
def test_bva_max_seats(tc, seats, valid):
    errors, _ = validate_course(valid_course_form(max_seats=seats))
    assert (not any("Maximum seats" in e for e in errors)) is valid


@pytest.mark.parametrize("tc, available, should_succeed, seats_after", [
    ("BB-BV19", 0, False, 0),   # no seat left
    ("BB-BV20", 1, True, 0),    # exactly the last seat
    ("BB-BV21", 2, True, 1),    # one above the boundary
])
def test_bva_available_seats_at_reservation(app, tc, available, should_succeed, seats_after):
    student = make_student()
    course = make_course(seats=10, available=available)
    if should_succeed:
        reserve_course(student.student_id, course.course_id)
    else:
        with pytest.raises(ServiceError):
            reserve_course(student.student_id, course.course_id)
    db.session.expire_all()
    assert db.session.get(Course, course.course_id).available_seats == seats_after


@pytest.mark.parametrize("tc, start_offset, allowed", [
    ("BB-BV22", -1, False),  # course started yesterday
    ("BB-BV23", 0, False),   # course starts today
    ("BB-BV24", 1, True),    # course starts tomorrow (last day to cancel is today)
])
def test_bva_cancellation_deadline(app, tc, start_offset, allowed):
    student = make_student()
    course = make_course(start_offset=start_offset)
    reservation = reserve_course(student.student_id, course.course_id)
    if allowed:
        assert cancel_reservation(reservation.reservation_id, student.student_id).status == "Cancelled"
    else:
        with pytest.raises(InvalidStateError):
            cancel_reservation(reservation.reservation_id, student.student_id)


# ================================================ 3. DECISION TABLE TESTING ==
# Conditions: C1 logged in | C2 course open (not Upcoming) | C3 not already reserved | C4 seat available
# R1: Y Y Y Y -> reserve   R2: N - - - -> redirect to login   R3: Y N - - -> "not opened"
# R4: Y Y N - -> "already have"   R5: Y Y Y N -> "full"
@pytest.mark.parametrize("tc, logged_in, status, already, available, expected", [
    ("BB-DT1", True, "Available", False, 5, "Seat reserved!"),
    ("BB-DT2", False, "Available", False, 5, "LOGIN"),
    ("BB-DT3", True, "Upcoming", False, 5, "have not opened yet"),
    ("BB-DT4", True, "Available", True, 5, "already have an active reservation"),
    ("BB-DT5", True, "Available", False, 0, "this course is full"),
])
def test_decision_table_reservation(client, tc, logged_in, status, already, available, expected):
    student = make_student()
    course = make_course(seats=10, available=available, status=status)
    if already:
        reserve_course(student.student_id, course.course_id)
    if logged_in:
        login_student(client)
    response = client.post(f"/courses/{course.course_id}/reserve", follow_redirects=False)
    if expected == "LOGIN":
        assert response.status_code == 302 and "/login" in response.location
        return
    page = client.get(response.location).data.decode()
    assert expected in page


# ============================================== 4. STATE TRANSITION TESTING ==
#   [*] --reserve--> Pending --approve--> Confirmed
#   Pending/Confirmed --cancel(student)--> Cancelled      (seat released)
#   Pending/Confirmed --reject(admin)----> Rejected       (seat released)
#   Cancelled / Rejected are final states: every further event is invalid.
def _new_reservation():
    student, course = make_student(), make_course(seats=5)
    return student, course, reserve_course(student.student_id, course.course_id)


def test_st1_reserve_creates_pending(app):
    _, _, r = _new_reservation()
    assert r.status == ReservationStatus.PENDING


def test_st2_pending_to_confirmed_on_approve(app):
    _, _, r = _new_reservation()
    assert approve_reservation(r.reservation_id).status == ReservationStatus.CONFIRMED


def test_st3_pending_to_cancelled_on_cancel(app):
    s, _, r = _new_reservation()
    assert cancel_reservation(r.reservation_id, s.student_id).status == ReservationStatus.CANCELLED


def test_st4_confirmed_to_cancelled_on_cancel(app):
    s, _, r = _new_reservation()
    approve_reservation(r.reservation_id)
    assert cancel_reservation(r.reservation_id, s.student_id).status == ReservationStatus.CANCELLED


def test_st5_pending_to_rejected_on_reject(app):
    _, _, r = _new_reservation()
    assert reject_reservation(r.reservation_id).status == ReservationStatus.REJECTED


def test_st6_confirmed_to_rejected_on_reject(app):
    _, _, r = _new_reservation()
    approve_reservation(r.reservation_id)
    assert reject_reservation(r.reservation_id).status == ReservationStatus.REJECTED


def test_st7_confirmed_cannot_be_approved_again(app):
    _, _, r = _new_reservation()
    approve_reservation(r.reservation_id)
    with pytest.raises(InvalidStateError):
        approve_reservation(r.reservation_id)


def test_st8_cancelled_is_final_state(app):
    s, _, r = _new_reservation()
    cancel_reservation(r.reservation_id, s.student_id)
    for event in (lambda: approve_reservation(r.reservation_id),
                  lambda: reject_reservation(r.reservation_id),
                  lambda: cancel_reservation(r.reservation_id, s.student_id)):
        with pytest.raises(InvalidStateError):
            event()


def test_st9_rejected_is_final_state(app):
    s, _, r = _new_reservation()
    reject_reservation(r.reservation_id)
    with pytest.raises(InvalidStateError):
        cancel_reservation(r.reservation_id, s.student_id)


def test_st10_course_available_full_available(app):
    """Course status transitions driven by seat count: Available -> Full -> Available."""
    s1, s2 = make_student(), make_student(email="second@test.com")
    course = make_course(seats=1)
    r = reserve_course(s1.student_id, course.course_id)
    assert db.session.get(Course, course.course_id).status == "Full"
    cancel_reservation(r.reservation_id, s1.student_id)
    assert db.session.get(Course, course.course_id).status == "Available"
    reserve_course(s2.student_id, course.course_id)
    assert db.session.get(Course, course.course_id).status == "Full"


# ======================================================= 5. ERROR GUESSING ==
def test_eg1_sql_injection_in_search_is_harmless(client):
    make_course()
    response = client.get("/courses/?q=' OR '1'='1' --")
    assert response.status_code == 200
    assert b"0</strong> courses found" in response.data   # treated as plain text
    assert Course.query.count() == 1                        # table intact


def test_eg2_script_tag_in_name_rejected():
    assert validate_full_name("<script>alert(1)</script>") != []


def test_eg3_xss_in_search_is_escaped(client):
    response = client.get("/courses/?q=<script>alert(1)</script>")
    assert b"<script>alert(1)</script>" not in response.data
    assert b"&lt;script&gt;" in response.data


def test_eg4_whitespace_only_fields_rejected(client):
    response = client.post("/register", data={"full_name": "   ", "email": "   ", "password": " ",
                                              "confirm_password": " "})
    assert response.status_code == 422


def test_eg5_reserve_nonexistent_course_id(client):
    make_student()
    login_student(client)
    response = client.post("/courses/999999/reserve", follow_redirects=True)
    assert b"Course not found" in response.data or response.status_code == 404


def test_eg6_negative_fee_rejected():
    errors, _ = validate_course(valid_course_form(fee="-100"))
    assert any("Fee" in e for e in errors)


def test_eg7_view_other_students_confirmation_forbidden(client):
    owner = make_student()
    course = make_course()
    r = reserve_course(owner.student_id, course.course_id)
    make_student(email="intruder@test.com")
    login_student(client, email="intruder@test.com")
    assert client.get(f"/reservations/{r.reservation_id}/confirmation").status_code == 404


def test_eg8_open_redirect_blocked(client):
    make_student()
    response = client.post("/login?next=https://evil.example.com",
                           data={"email": "student@test.com", "password": "Student@123"})
    assert response.location.endswith("/dashboard")


def test_eg9_get_request_cannot_reserve(client):
    make_student()
    course = make_course()
    login_student(client)
    assert client.get(f"/courses/{course.course_id}/reserve").status_code == 405
    assert Reservation.query.count() == 0


def test_eg10_end_date_before_start_date_rejected():
    start = date.today() + timedelta(days=10)
    errors, _ = validate_course(valid_course_form(start_date=start.isoformat(),
                                                  end_date=(start - timedelta(days=1)).isoformat()))
    assert any("End date" in e for e in errors)
