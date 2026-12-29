"""Small JSON API consumed by frontend JavaScript (live search and seat checks)."""
from flask import Blueprint, jsonify, request, url_for
from sqlalchemy import text

from ..extensions import db
from ..services import NotFoundError
from ..services.course_service import get_course, search_courses

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _course_json(course):
    return {
        "course_id": course.course_id,
        "course_code": course.course_code,
        "title": course.title,
        "category": course.category.name,
        "instructor": course.instructor_name,
        "level": course.level,
        "duration_weeks": course.duration_weeks,
        "fee": float(course.fee),
        "max_seats": course.max_seats,
        "available_seats": course.available_seats,
        "status": course.status,
        "start_date": course.start_date.isoformat(),
        "end_date": course.end_date.isoformat(),
        "url": url_for("courses.course_detail", course_id=course.course_id),
    }


@api_bp.route("/health")
def health():
    """Reports whether the backend can reach the database."""
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify(status="ok", database="connected", engine=db.engine.dialect.name)
    except Exception as exc:  # pragma: no cover - exercised only when DB is down
        return jsonify(status="error", database="unreachable", detail=str(exc)), 503


@api_bp.route("/courses")
def courses():
    query = search_courses(
        q=request.args.get("q"), category_id=request.args.get("category", type=int),
        level=request.args.get("level"), duration=request.args.get("duration"),
        status=request.args.get("status"),
    )
    items = query.limit(min(request.args.get("limit", 20, type=int), 50)).all()
    return jsonify(count=len(items), courses=[_course_json(c) for c in items])


@api_bp.route("/courses/<int:course_id>/availability")
def availability(course_id):
    try:
        course = get_course(course_id)
    except NotFoundError:
        return jsonify(error="Course not found"), 404
    return jsonify(
        course_id=course.course_id, available_seats=course.available_seats,
        max_seats=course.max_seats, status=course.status, reservable=course.is_reservable,
    )
