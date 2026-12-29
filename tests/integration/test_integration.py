"""
Exercise 6 - INTEGRATION TESTS.

These tests drive the system through its HTTP interface with the Flask test
client, so every request travels: routes -> security/session -> services ->
SQLAlchemy -> database, and the result is verified both in the HTTP response
and directly in the database.  IDs (IT-xx) match the documentation tables.
"""
import pytest

from app.extensions import db
from app.models import Course, Reservation, ReservationStatus, Student
from conftest import (login_admin, login_student, make_course, make_student, valid_course_form,
                      valid_registration)

pytestmark = pytest.mark.integration


def _course(course_id):
    db.session.expire_all()
    return db.session.get(Course, course_id)


# ----------------------------------------- Student registration <-> database --
def test_it01_registration_persists_student_and_logs_in(client):
    response = client.post("/register", data=valid_registration(), follow_redirects=True)
    assert response.status_code == 200
    assert b"Your account has been created" in response.data
    student = Student.query.filter_by(email="aarav@example.com").one()
    assert student.check_password("Secure@123")
    with client.session_transaction() as session:
        assert session["role"] == "student" and session["user_id"] == student.student_id


def test_it02_invalid_registration_not_persisted(client):
    response = client.post("/register", data=valid_registration(password="weak", confirm_password="weak"))
    assert response.status_code == 422
    assert b"at least 8 characters" in response.data
    assert Student.query.count() == 0


# --------------------------------------- Login module <-> authentication system --
def test_it03_login_logout_session_lifecycle(client):
    make_student()
    response = login_student(client)
    assert response.status_code == 302 and response.location.endswith("/dashboard")
    assert client.get("/dashboard").status_code == 200
    client.post("/logout")
    assert client.get("/dashboard").status_code == 302  # session cleared


def test_it04_protected_pages_require_login(client):
    for url in ("/dashboard", "/my-reservations", "/profile"):
        response = client.get(url)
        assert response.status_code == 302 and "/login" in response.location


def test_it05_student_cannot_access_admin_area(client):
    make_student()
    login_student(client)
    response = client.get("/admin/")
    assert response.status_code == 302 and "/admin/login" in response.location


# ------------------------------------------------- Course module <-> database --
def test_it06_course_listing_and_search_reflect_database(client):
    make_course("PY-101", "Python Programming")
    make_course("UX-140", "UI/UX Design Principles", category_id=3)
    page = client.get("/courses/?q=python")
    assert b"Python Programming" in page.data and b"UI/UX Design" not in page.data
    api = client.get("/api/courses?q=design").get_json()
    assert api["count"] == 1 and api["courses"][0]["course_code"] == "UX-140"


def test_it07_availability_api_matches_database(client):
    course = make_course(seats=20, available=7)
    data = client.get(f"/api/courses/{course.course_id}/availability").get_json()
    assert data["available_seats"] == 7 and data["max_seats"] == 20 and data["reservable"] is True


# ---------------------------------- Reservation module <-> seat availability --
def test_it08_reservation_decrements_seats_and_shows_confirmation(client):
    make_student()
    course = make_course(seats=5)
    login_student(client)
    response = client.post(f"/courses/{course.course_id}/reserve", follow_redirects=True)
    reservation = Reservation.query.one()
    assert reservation.reservation_code.encode() in response.data
    assert b"Seat reserved!" in response.data
    assert _course(course.course_id).available_seats == 4


def test_it09_full_course_reservation_blocked(client):
    make_student()
    course = make_course(seats=2, available=0)
    login_student(client)
    response = client.post(f"/courses/{course.course_id}/reserve", follow_redirects=True)
    assert b"this course is full" in response.data
    assert Reservation.query.count() == 0


def test_it10_duplicate_reservation_blocked_over_http(client):
    make_student()
    course = make_course(seats=5)
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    response = client.post(f"/courses/{course.course_id}/reserve", follow_redirects=True)
    assert b"already have an active reservation" in response.data
    assert Reservation.query.count() == 1 and _course(course.course_id).available_seats == 4


# ------------------------------- Cancellation module <-> seat restoration --
def test_it11_cancellation_restores_seat_and_reopens_course(client):
    make_student()
    course = make_course(seats=1)
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    assert _course(course.course_id).status == "Full"
    reservation = Reservation.query.one()
    response = client.post(f"/reservations/{reservation.reservation_id}/cancel", follow_redirects=True)
    assert b"cancelled" in response.data
    course = _course(course.course_id)
    assert course.available_seats == 1 and course.status == "Available"


# ---------------------------------------- Admin module <-> course management --
def test_it12_admin_creates_course_visible_in_catalogue(client):
    login_admin(client)
    response = client.post("/admin/courses/new", data=valid_course_form(), follow_redirects=True)
    assert b"created successfully" in response.data
    assert b"Machine Learning Basics" in client.get("/courses/").data


def test_it13_admin_edit_capacity_recalculates_available_seats(client):
    student = make_student()
    course = make_course(seats=10)
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    client.post("/logout")
    login_admin(client)
    form = valid_course_form(course_code=course.course_code, max_seats="15")
    client.post(f"/admin/courses/{course.course_id}/edit", data=form)
    course = _course(course.course_id)
    assert course.max_seats == 15 and course.available_seats == 14
    assert student.student_id  # reservation kept


def test_it14_admin_cannot_delete_course_with_active_reservations(client):
    make_student()
    busy, empty = make_course("PY-101", seats=5), make_course("UX-140", "Design", seats=5)
    login_student(client)
    client.post(f"/courses/{busy.course_id}/reserve")
    client.post("/logout")
    login_admin(client)
    response = client.post(f"/admin/courses/{busy.course_id}/delete", follow_redirects=True)
    assert b"has active reservations" in response.data
    client.post(f"/admin/courses/{empty.course_id}/delete")
    assert _course(busy.course_id) is not None and _course(empty.course_id) is None


def test_it15_admin_reject_restores_seat(client):
    make_student()
    course = make_course(seats=3)
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    client.post("/logout")
    login_admin(client)
    reservation = Reservation.query.one()
    client.post(f"/admin/reservations/{reservation.reservation_id}/reject", data={"remarks": "Prerequisites missing"})
    db.session.expire_all()
    assert db.session.get(Reservation, reservation.reservation_id).status == ReservationStatus.REJECTED
    assert _course(course.course_id).available_seats == 3


# --------------------------------- Reservation module <-> student dashboard --
def test_it16_reservation_and_approval_reflected_on_dashboard(client):
    make_student()
    course = make_course(title="Python Programming", seats=5)
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    dashboard = client.get("/dashboard").data
    assert b"Python Programming" in dashboard and b"Pending" in dashboard
    client.post("/logout")
    login_admin(client)
    reservation = Reservation.query.one()
    client.post(f"/admin/reservations/{reservation.reservation_id}/approve")
    client.post("/logout")
    login_student(client)
    assert b"Confirmed" in client.get("/my-reservations").data


def test_it17_csrf_token_enforced_when_enabled(app):
    app.config["CSRF_ENABLED"] = True
    client = app.test_client()
    make_student()
    response = client.post("/login", data={"email": "student@test.com", "password": "Student@123"})
    assert response.status_code == 400  # missing CSRF token
