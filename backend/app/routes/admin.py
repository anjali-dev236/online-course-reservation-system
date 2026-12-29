"""Administrator module: dashboard, course/student/reservation management, reports."""
import csv
import io

from flask import (Blueprint, Response, abort, flash, redirect, render_template, request,
                   url_for)
from sqlalchemy import or_

from ..extensions import db
from ..models import (Course, CourseLevel, CourseStatus, Reservation, ReservationStatus,
                      Student)
from ..security import admin_required, safe_next_url
from ..services import ServiceError, ValidationError
from ..services.course_service import (all_categories, create_course, delete_course,
                                       get_course, search_courses, update_course)
from ..services.report_service import (admin_statistics, category_report, course_occupancy,
                                       recent_reservations)
from ..services.reservation_service import approve_reservation, reject_reservation

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_required
def dashboard():
    return render_template(
        "admin/dashboard.html", stats=admin_statistics(), recent=recent_reservations(6),
        occupancy=course_occupancy(limit=6), categories=category_report(),
    )


# ------------------------------------------------------------- courses ----
@admin_bp.route("/courses")
@admin_required
def courses():
    q = request.args.get("q", "")
    status = request.args.get("status", "")
    return render_template(
        "admin/courses.html", courses=search_courses(q=q, status=status, sort="name").all(),
        q=q, status=status, statuses=CourseStatus.ALL,
    )


def _course_form(course=None, form=None, status_code=200):
    return render_template(
        "admin/course_form.html", course=course, form=form or {},
        categories=all_categories(), levels=CourseLevel.ALL,
    ), status_code


def _course_to_form(course):
    return {
        "course_code": course.course_code, "title": course.title,
        "description": course.description, "instructor_name": course.instructor_name,
        "category_id": course.category_id, "duration_weeks": course.duration_weeks,
        "fee": course.fee, "level": course.level, "max_seats": course.max_seats,
        "start_date": course.start_date.isoformat(), "end_date": course.end_date.isoformat(),
        "status": CourseStatus.UPCOMING if course.status == CourseStatus.UPCOMING else CourseStatus.AVAILABLE,
    }


@admin_bp.route("/courses/new", methods=["GET", "POST"])
@admin_required
def course_new():
    if request.method == "POST":
        try:
            course = create_course(request.form)
        except ValidationError as exc:
            for message in exc.errors:
                flash(message, "danger")
            return _course_form(form=request.form.to_dict(), status_code=422)
        flash(f"Course '{course.title}' created successfully.", "success")
        return redirect(url_for("admin.courses"))
    return _course_form()


@admin_bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@admin_required
def course_edit(course_id):
    try:
        course = get_course(course_id)
    except ServiceError:
        abort(404)
    if request.method == "POST":
        try:
            update_course(course_id, request.form)
        except ValidationError as exc:
            for message in exc.errors:
                flash(message, "danger")
            return _course_form(course, request.form.to_dict(), 422)
        flash(f"Course '{course.title}' updated successfully.", "success")
        return redirect(url_for("admin.courses"))
    return _course_form(course, _course_to_form(course))


@admin_bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@admin_required
def course_delete(course_id):
    try:
        title = get_course(course_id).title
        delete_course(course_id)
    except ServiceError as exc:
        flash(str(exc), "danger")
    else:
        flash(f"Course '{title}' deleted.", "success")
    return redirect(url_for("admin.courses"))


# ------------------------------------------------------------ students ----
@admin_bp.route("/students")
@admin_required
def students():
    q = request.args.get("q", "").strip()
    query = Student.query
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Student.full_name.ilike(like), Student.email.ilike(like)))
    return render_template("admin/students.html",
                           students=query.order_by(Student.created_at.desc()).all(), q=q)


@admin_bp.route("/students/<int:student_id>")
@admin_required
def student_detail(student_id):
    student = db.session.get(Student, student_id) or abort(404)
    reservations = student.reservations.order_by(Reservation.reserved_at.desc()).all()
    return render_template("admin/student_detail.html", student=student, reservations=reservations)


@admin_bp.route("/students/<int:student_id>/toggle", methods=["POST"])
@admin_required
def student_toggle(student_id):
    student = db.session.get(Student, student_id) or abort(404)
    student.is_active = not student.is_active
    db.session.commit()
    flash(f"Account for {student.full_name} {'activated' if student.is_active else 'deactivated'}.", "success")
    return redirect(safe_next_url("admin.students"))


# -------------------------------------------------------- reservations ----
@admin_bp.route("/reservations")
@admin_required
def reservations():
    status = request.args.get("status", "")
    course_id = request.args.get("course", type=int)
    q = request.args.get("q", "").strip()
    query = Reservation.query.join(Student).join(Course)
    if status in ReservationStatus.ALL:
        query = query.filter(Reservation.status == status)
    if course_id:
        query = query.filter(Reservation.course_id == course_id)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Reservation.reservation_code.ilike(like),
                                 Student.full_name.ilike(like), Student.email.ilike(like),
                                 Course.title.ilike(like)))
    return render_template(
        "admin/reservations.html",
        reservations=query.order_by(Reservation.reserved_at.desc()).all(),
        status=status, course_id=course_id, q=q, statuses=ReservationStatus.ALL,
        courses=Course.query.order_by(Course.title).all(), stats=admin_statistics(),
    )


@admin_bp.route("/reservations/<int:reservation_id>/<string:action>", methods=["POST"])
@admin_required
def reservation_action(reservation_id, action):
    remarks = (request.form.get("remarks") or "").strip()[:255] or None
    try:
        if action == "approve":
            reservation = approve_reservation(reservation_id, remarks)
            flash(f"Reservation {reservation.reservation_code} approved.", "success")
        elif action == "reject":
            reservation = reject_reservation(reservation_id, remarks)
            flash(f"Reservation {reservation.reservation_code} rejected and seat released.", "success")
        else:
            abort(404)
    except ServiceError as exc:
        flash(str(exc), "danger")
    return redirect(safe_next_url("admin.reservations"))


# ------------------------------------------------------------- reports ----
@admin_bp.route("/reports")
@admin_required
def reports():
    return render_template("admin/reports.html", stats=admin_statistics(),
                           categories=category_report(), occupancy=course_occupancy())


@admin_bp.route("/reports/reservations.csv")
@admin_required
def reservations_csv():
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Reservation Code", "Student", "Email", "Course Code", "Course",
                     "Status", "Amount", "Reserved At"])
    for r in Reservation.query.order_by(Reservation.reserved_at.desc()).all():
        writer.writerow([r.reservation_code, r.student.full_name, r.student.email,
                         r.course.course_code, r.course.title, r.status, r.amount,
                         r.reserved_at.strftime("%Y-%m-%d %H:%M")])
    return Response(buffer.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=reservations_report.csv"})
