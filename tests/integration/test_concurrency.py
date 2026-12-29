"""
IT-18 - Concurrency: two (or more) students must never both obtain the last seat.

Ten threads, each with its own database connection and transaction, try to
reserve the single remaining seat at the same moment.  Exactly one must
succeed.  By default the test uses a temporary SQLite *file* (real separate
connections); set TEST_MYSQL_URL to run the same test against MySQL/InnoDB:

    set TEST_MYSQL_URL=mysql+pymysql://user:pass@localhost/ocrs_test
"""
import os
import threading

import pytest

from app import create_app
from app.extensions import db
from app.models import Category, Course, Reservation, Student
from app.services import CourseFullError
from app.services.reservation_service import reserve_course

pytestmark = pytest.mark.integration

THREADS = 10


@pytest.fixture
def concurrent_app(tmp_path):
    url = os.getenv("TEST_MYSQL_URL") or f"sqlite:///{tmp_path / 'race.db'}"
    options = {} if url.startswith("mysql") else {"connect_args": {"timeout": 30}}
    app = create_app("testing", SQLALCHEMY_DATABASE_URI=url, SQLALCHEMY_ENGINE_OPTIONS=options)
    with app.app_context():
        db.drop_all()
        db.create_all()
        from conftest import make_course
        db.session.add(Category(category_id=1, name="Programming"))
        db.session.commit()
        for i in range(THREADS):
            student = Student(full_name=f"Student {i}", email=f"s{i}@race.test")
            student.set_password("Student@123")
            db.session.add(student)
        db.session.commit()
        course_id = make_course(seats=30, available=1).course_id
    yield app, course_id
    with app.app_context():
        db.drop_all()
        db.engine.dispose()


def test_it18_last_seat_cannot_be_double_booked(concurrent_app):
    app, course_id = concurrent_app
    barrier = threading.Barrier(THREADS)
    outcomes, lock = [], threading.Lock()

    def attempt(student_id):
        with app.app_context():
            barrier.wait()                       # start all threads together
            try:
                reserve_course(student_id, course_id)
                result = "reserved"
            except CourseFullError:
                result = "full"
            except Exception as exc:             # anything else is a test failure
                result = f"error: {exc!r}"
            finally:
                db.session.remove()
            with lock:
                outcomes.append(result)

    threads = [threading.Thread(target=attempt, args=(sid,)) for sid in range(1, THREADS + 1)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert outcomes.count("reserved") == 1, outcomes
    assert outcomes.count("full") == THREADS - 1, outcomes
    with app.app_context():
        course = db.session.get(Course, course_id)
        assert course.available_seats == 0 and course.status == "Full"
        assert Reservation.query.count() == 1
