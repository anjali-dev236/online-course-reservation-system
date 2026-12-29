"""Course catalogue: searching, filtering, CRUD and status maintenance."""
from sqlalchemy import or_

from ..extensions import db
from ..models import Category, Course, CourseLevel, CourseStatus, Reservation, ReservationStatus
from . import InvalidStateError, NotFoundError, ValidationError
from .validators import validate_course

# Duration filter buckets (weeks)
DURATION_BUCKETS = {
    "short": (1, 4),      # up to 4 weeks
    "medium": (5, 8),     # 5 - 8 weeks
    "long": (9, 52),      # more than 8 weeks
}

SORT_OPTIONS = {
    "newest": Course.created_at.desc(),
    "start": Course.start_date.asc(),
    "fee_low": Course.fee.asc(),
    "fee_high": Course.fee.desc(),
    "seats": Course.available_seats.desc(),
    "name": Course.title.asc(),
}


def compute_status(course: Course) -> str:
    """Derive the course status from seat availability.

    An 'Upcoming' course stays Upcoming (enrolment not yet open) regardless of
    seats; otherwise the course is Full when no seats remain, else Available.
    """
    if course.status == CourseStatus.UPCOMING:
        return CourseStatus.UPCOMING
    return CourseStatus.FULL if course.available_seats <= 0 else CourseStatus.AVAILABLE


def refresh_status(course: Course) -> None:
    course.status = compute_status(course)


def get_course(course_id: int) -> Course:
    course = db.session.get(Course, course_id)
    if course is None:
        raise NotFoundError("Course not found.")
    return course


def search_courses(q=None, category_id=None, level=None, duration=None,
                   status=None, sort="start"):
    """Return a query of courses matching the search text and filters.

    ``q`` matches course name, course code, instructor or category name.
    """
    query = Course.query.join(Category)
    q = (q or "").strip()
    if q:
        like = f"%{q}%"
        query = query.filter(or_(
            Course.title.ilike(like),
            Course.course_code.ilike(like),
            Course.instructor_name.ilike(like),
            Category.name.ilike(like),
        ))
    if category_id:
        query = query.filter(Course.category_id == int(category_id))
    if level in CourseLevel.ALL:
        query = query.filter(Course.level == level)
    if duration in DURATION_BUCKETS:
        low, high = DURATION_BUCKETS[duration]
        query = query.filter(Course.duration_weeks.between(low, high))
    if status in CourseStatus.ALL:
        query = query.filter(Course.status == status)
    return query.order_by(SORT_OPTIONS.get(sort, SORT_OPTIONS["start"]), Course.course_id)


def active_reservation_count(course_id: int) -> int:
    return Reservation.query.filter(
        Reservation.course_id == course_id,
        Reservation.status.in_(ReservationStatus.ACTIVE),
    ).count()


def _ensure_unique_code(code: str, exclude_id=None):
    query = Course.query.filter(Course.course_code == code)
    if exclude_id:
        query = query.filter(Course.course_id != exclude_id)
    if query.first():
        raise ValidationError(f"Course code '{code}' is already in use.")


def create_course(data: dict) -> Course:
    errors, cleaned = validate_course(data)
    if errors:
        raise ValidationError(errors)
    if not db.session.get(Category, cleaned["category_id"]):
        raise ValidationError("Selected category does not exist.")
    _ensure_unique_code(cleaned["course_code"])

    course = Course(**cleaned)
    course.available_seats = cleaned["max_seats"]
    refresh_status(course)
    db.session.add(course)
    db.session.commit()
    return course


def update_course(course_id: int, data: dict) -> Course:
    course = get_course(course_id)
    booked = active_reservation_count(course_id)
    errors, cleaned = validate_course(data, booked_seats=booked)
    if errors:
        raise ValidationError(errors)
    if not db.session.get(Category, cleaned["category_id"]):
        raise ValidationError("Selected category does not exist.")
    _ensure_unique_code(cleaned["course_code"], exclude_id=course_id)

    for field, value in cleaned.items():
        setattr(course, field, value)
    # Re-derive available seats from the authoritative count of active reservations
    course.available_seats = cleaned["max_seats"] - booked
    refresh_status(course)
    db.session.commit()
    return course


def delete_course(course_id: int) -> None:
    """Delete a course.  Refused while students hold active reservations."""
    course = get_course(course_id)
    if active_reservation_count(course_id):
        raise InvalidStateError(
            "This course has active reservations. Reject or cancel them before deleting the course."
        )
    db.session.delete(course)  # historical (cancelled/rejected) reservations cascade
    db.session.commit()


def all_categories():
    return Category.query.order_by(Category.name).all()
