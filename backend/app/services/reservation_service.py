"""
Reservation business logic: reserve, cancel, approve, reject.

Concurrency safety
------------------
Two students must never both obtain the last seat.  ``reserve_course`` does
not do "read seats -> check -> write seats" in Python (a classic race).
Instead it issues ONE atomic conditional UPDATE:

    UPDATE courses SET available_seats = available_seats - 1
     WHERE course_id = :id AND available_seats > 0

InnoDB row-locks the course row for the duration of the transaction, so a
second concurrent transaction waits, re-evaluates ``available_seats > 0`` and
updates 0 rows -> it receives CourseFullError.  Duplicate reservations are
blocked twice: by an explicit check (friendly message) and by the UNIQUE
``active_key`` column (guaranteed even under concurrency).
"""
import secrets
from datetime import date, datetime

from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Course, CourseStatus, Reservation, ReservationStatus
from . import (CourseFullError, CourseNotReservableError, DuplicateReservationError,
               InvalidStateError, NotFoundError)
from .course_service import refresh_status


def generate_reservation_code() -> str:
    """Unique, non-guessable code e.g. RSV-20261103-7F3A9C."""
    return f"RSV-{datetime.utcnow():%Y%m%d}-{secrets.token_hex(3).upper()}"


def make_active_key(student_id: int, course_id: int) -> str:
    return f"{student_id}:{course_id}"


def has_active_reservation(student_id: int, course_id: int) -> bool:
    return Reservation.query.filter_by(
        active_key=make_active_key(student_id, course_id)
    ).first() is not None


def reserve_course(student_id: int, course_id: int, today: date | None = None) -> Reservation:
    """Reserve one seat in a course for a student.

    Raises NotFoundError, CourseNotReservableError, DuplicateReservationError
    or CourseFullError.  On success the seat count is decremented, the course
    status is refreshed and the new reservation (status Pending) is returned.
    """
    today = today or date.today()
    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found.")
    if course.status == CourseStatus.UPCOMING:
        raise CourseNotReservableError("Reservations for this course have not opened yet.")
    if course.end_date < today:
        raise CourseNotReservableError("This course has already ended.")
    if has_active_reservation(student_id, course_id):
        raise DuplicateReservationError("You already have an active reservation for this course.")

    # Atomic, race-free seat decrement (see module docstring)
    result = db.session.execute(
        update(Course)
        .where(Course.course_id == course_id, Course.available_seats > 0)
        .values(available_seats=Course.available_seats - 1)
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 0:
        db.session.rollback()
        raise CourseFullError("Sorry, this course is full. No seats are available.")

    reservation = Reservation(
        reservation_code=generate_reservation_code(),
        student_id=student_id,
        course_id=course_id,
        status=ReservationStatus.PENDING,
        active_key=make_active_key(student_id, course_id),
        amount=course.fee,
    )
    db.session.add(reservation)
    try:
        db.session.flush()
    except IntegrityError:
        # Another request from the same student won the race -> undo seat change too
        db.session.rollback()
        raise DuplicateReservationError("You already have an active reservation for this course.")

    db.session.refresh(course)          # load the new seat count
    refresh_status(course)              # Available -> Full when the last seat goes
    db.session.commit()
    return reservation


def _release_seat(course_id: int) -> None:
    """Atomically give one seat back (never above max_seats)."""
    db.session.execute(
        update(Course)
        .where(Course.course_id == course_id, Course.available_seats < Course.max_seats)
        .values(available_seats=Course.available_seats + 1)
        .execution_options(synchronize_session=False)
    )


def _close_reservation(reservation: Reservation, new_status: str, remarks=None) -> Reservation:
    reservation.status = new_status
    reservation.active_key = None          # frees the UNIQUE slot -> student may re-book
    reservation.cancelled_at = datetime.utcnow()
    if remarks:
        reservation.admin_remarks = remarks
    _release_seat(reservation.course_id)
    db.session.flush()
    db.session.refresh(reservation.course)
    refresh_status(reservation.course)     # Full -> Available when a seat frees up
    db.session.commit()
    return reservation


def cancel_reservation(reservation_id: int, student_id: int, today: date | None = None) -> Reservation:
    """Student-initiated cancellation.  Allowed only before the course start date."""
    today = today or date.today()
    reservation = db.session.get(Reservation, reservation_id)
    if reservation is None or reservation.student_id != student_id:
        raise NotFoundError("Reservation not found.")
    if not reservation.is_active:
        raise InvalidStateError(f"A {reservation.status.lower()} reservation cannot be cancelled.")
    if reservation.course.start_date <= today:
        raise InvalidStateError("Reservations can only be cancelled before the course start date.")
    return _close_reservation(reservation, ReservationStatus.CANCELLED)


def approve_reservation(reservation_id: int, remarks=None) -> Reservation:
    """Admin approval: Pending -> Confirmed."""
    reservation = db.session.get(Reservation, reservation_id)
    if reservation is None:
        raise NotFoundError("Reservation not found.")
    if reservation.status != ReservationStatus.PENDING:
        raise InvalidStateError("Only pending reservations can be approved.")
    reservation.status = ReservationStatus.CONFIRMED
    if remarks:
        reservation.admin_remarks = remarks
    db.session.commit()
    return reservation


def reject_reservation(reservation_id: int, remarks=None) -> Reservation:
    """Admin rejection of a Pending or Confirmed reservation; the seat is restored."""
    reservation = db.session.get(Reservation, reservation_id)
    if reservation is None:
        raise NotFoundError("Reservation not found.")
    if not reservation.is_active:
        raise InvalidStateError("Only pending or confirmed reservations can be rejected.")
    return _close_reservation(reservation, ReservationStatus.REJECTED, remarks)


def student_reservations(student_id: int, status: str | None = None):
    query = Reservation.query.filter_by(student_id=student_id)
    if status == "active":
        query = query.filter(Reservation.status.in_(ReservationStatus.ACTIVE))
    elif status in ReservationStatus.ALL:
        query = query.filter_by(status=status)
    return query.order_by(Reservation.reserved_at.desc(), Reservation.reservation_id.desc())
