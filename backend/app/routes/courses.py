"""Course catalogue (browse / search / filter / details) and seat reservation."""
from flask import Blueprint, current_app, flash, g, redirect, render_template, request, url_for

from ..models import CourseLevel, Reservation, ReservationStatus
from ..security import student_required
from ..services import NotFoundError, ServiceError
from ..services.course_service import all_categories, get_course, search_courses
from ..services.reservation_service import reserve_course

courses_bp = Blueprint("courses", __name__, url_prefix="/courses")


@courses_bp.route("/")
def list_courses():
    filters = {
        "q": request.args.get("q", "").strip(),
        "category_id": request.args.get("category", type=int),
        "level": request.args.get("level", ""),
        "duration": request.args.get("duration", ""),
        "status": request.args.get("status", ""),
        "sort": request.args.get("sort", "start"),
    }
    page = request.args.get("page", 1, type=int)
    pagination = search_courses(**filters).paginate(
        page=page, per_page=current_app.config["COURSES_PER_PAGE"], error_out=False,
    )
    return render_template(
        "courses/list.html", pagination=pagination, courses=pagination.items,
        filters=filters, categories=all_categories(), levels=CourseLevel.ALL,
    )


@courses_bp.route("/<int:course_id>")
def course_detail(course_id):
    try:
        course = get_course(course_id)
    except NotFoundError:
        return render_template("errors/error.html", code=404, title="Course not found",
                               message="This course does not exist or has been removed."), 404
    existing = None
    if g.student:
        existing = Reservation.query.filter(
            Reservation.student_id == g.student.student_id,
            Reservation.course_id == course_id,
            Reservation.status.in_(ReservationStatus.ACTIVE),
        ).first()
    # Up to three other courses from the same category
    related = [c for c in search_courses(category_id=course.category_id).limit(4)
               if c.course_id != course_id][:3]
    return render_template("courses/detail.html", course=course, existing=existing, related=related)


@courses_bp.route("/<int:course_id>/reserve", methods=["POST"])
@student_required
def reserve(course_id):
    try:
        reservation = reserve_course(g.student.student_id, course_id)
    except ServiceError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("courses.course_detail", course_id=course_id))
    flash("Seat reserved successfully! Your booking confirmation is below.", "success")
    return redirect(url_for("student.confirmation", reservation_id=reservation.reservation_id))
