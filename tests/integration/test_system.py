"""
System-level tests (Exercise 8): every page of the integrated application is
requested end-to-end, plus profile management, admin reports and the seed data
consistency check.
"""
import pytest
from sqlalchemy import func

from app.extensions import db
from app.models import Course, Reservation, ReservationStatus, Student
from app.seed import seed_database
from conftest import login_admin, login_student, make_course, make_student

pytestmark = pytest.mark.integration


def test_st01_seed_data_is_consistent(app):
    """available_seats must equal max_seats minus active reservations for every course."""
    from app.models import Admin, Category
    Reservation.query.delete(); Course.query.delete(); Category.query.delete(); Admin.query.delete()
    db.session.commit()
    seed_database()
    assert Course.query.count() == 14 and Student.query.count() == 3
    for course in Course.query.all():
        active = Reservation.query.filter(Reservation.course_id == course.course_id,
                                          Reservation.status.in_(ReservationStatus.ACTIVE)).count()
        assert course.available_seats == course.max_seats - active, course.course_code
    assert db.session.query(func.count()).select_from(Course).filter_by(status="Full").scalar() == 1


def test_st02_all_public_pages_render(client):
    course = make_course()
    for url in ("/", "/courses/", f"/courses/{course.course_id}", "/login", "/register",
                "/admin/login", "/api/health"):
        assert client.get(url).status_code == 200, url
    assert client.get("/no-such-page").status_code == 404


def test_st03_all_student_pages_render(client):
    make_student()
    course = make_course()
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    reservation = Reservation.query.one()
    for url in ("/dashboard", "/my-reservations", "/my-reservations?tab=history",
                "/my-reservations?tab=all", "/profile",
                f"/reservations/{reservation.reservation_id}/confirmation"):
        assert client.get(url).status_code == 200, url


def test_st04_profile_update_and_password_change(client):
    make_student()
    login_student(client)
    client.post("/profile", data={"action": "profile", "full_name": "Updated Name", "phone": "9123456789"})
    db.session.expire_all()
    student = Student.query.one()
    assert student.full_name == "Updated Name" and student.phone == "9123456789"
    response = client.post("/profile", data={"action": "password", "current_password": "Wrong@123",
                                             "new_password": "Newpass@123", "confirm_password": "Newpass@123"},
                           follow_redirects=True)
    assert b"Current password is incorrect" in response.data
    client.post("/profile", data={"action": "password", "current_password": "Student@123",
                                  "new_password": "Newpass@123", "confirm_password": "Newpass@123"})
    client.post("/logout")
    assert login_student(client, password="Newpass@123").location.endswith("/dashboard")


def test_st05_all_admin_pages_render(client):
    student = make_student()
    course = make_course()
    login_admin(client)
    for url in ("/admin/", "/admin/courses", "/admin/courses?q=python&status=Available",
                "/admin/courses/new", f"/admin/courses/{course.course_id}/edit", "/admin/students",
                "/admin/students?q=test", f"/admin/students/{student.student_id}", "/admin/reservations",
                "/admin/reservations?status=Pending&q=test", "/admin/reports"):
        assert client.get(url).status_code == 200, url


def test_st06_admin_csv_report(client):
    make_student()
    course = make_course()
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    client.post("/logout")
    login_admin(client)
    response = client.get("/admin/reports/reservations.csv")
    assert response.mimetype == "text/csv"
    lines = response.data.decode().strip().splitlines()
    assert lines[0].startswith("Reservation Code") and len(lines) == 2


def test_st07_admin_deactivates_student_who_then_cannot_log_in(client):
    student = make_student()
    login_admin(client)
    client.post(f"/admin/students/{student.student_id}/toggle")
    client.post("/logout")
    response = login_student(client)
    assert response.status_code == 401 and b"deactivated" in response.data


def test_st08_invalid_admin_course_form_shows_errors(client):
    login_admin(client)
    response = client.post("/admin/courses/new", data={"course_code": "bad", "title": "x"})
    assert response.status_code == 422 and b"Course code must look like" in response.data
