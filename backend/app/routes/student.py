"""Student area: dashboard, reservations, confirmation, cancellation, profile."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..extensions import db
from ..models import CourseStatus, Reservation, ReservationStatus
from ..security import safe_next_url, student_required
from ..services import ServiceError, ValidationError
from ..services.auth_service import change_password, update_profile
from ..services.course_service import search_courses
from ..services.report_service import student_statistics
from ..services.reservation_service import cancel_reservation, student_reservations

student_bp = Blueprint("student", __name__)


@student_bp.route("/dashboard")
@student_required
def dashboard():
    sid = g.student.student_id
    active = student_reservations(sid, "active").all()
    reserved_ids = {r.course_id for r in active}
    recommended = [c for c in search_courses(status=CourseStatus.AVAILABLE, sort="seats").limit(8)
                   if c.course_id not in reserved_ids][:3]
    return render_template(
        "student/dashboard.html",
        stats=student_statistics(sid),
        active=active,
        recent=student_reservations(sid).limit(5).all(),
        recommended=recommended,
    )


@student_bp.route("/my-reservations")
@student_required
def my_reservations():
    tab = request.args.get("tab", "active")
    if tab not in ("active", "history", "all"):
        tab = "active"
    sid = g.student.student_id
    if tab == "history":
        reservations = student_reservations(sid).filter(
            Reservation.status.in_((ReservationStatus.CANCELLED, ReservationStatus.REJECTED))).all()
    else:
        reservations = student_reservations(sid, "active" if tab == "active" else None).all()
    return render_template("student/reservations.html", reservations=reservations, tab=tab,
                           stats=student_statistics(sid))


@student_bp.route("/reservations/<int:reservation_id>/confirmation")
@student_required
def confirmation(reservation_id):
    reservation = db.session.get(Reservation, reservation_id)
    if reservation is None or reservation.student_id != g.student.student_id:
        abort(404)
    return render_template("student/confirmation.html", reservation=reservation)


@student_bp.route("/reservations/<int:reservation_id>/cancel", methods=["POST"])
@student_required
def cancel(reservation_id):
    try:
        reservation = cancel_reservation(reservation_id, g.student.student_id)
    except ServiceError as exc:
        flash(str(exc), "danger")
    else:
        flash(f"Reservation {reservation.reservation_code} cancelled. Your seat has been released.", "success")
    return redirect(safe_next_url("student.my_reservations"))


@student_bp.route("/profile", methods=["GET", "POST"])
@student_required
def profile():
    if request.method == "POST":
        action = request.form.get("action")
        try:
            if action == "password":
                change_password(g.student, request.form.get("current_password"),
                                request.form.get("new_password"), request.form.get("confirm_password"))
                flash("Your password has been changed.", "success")
            else:
                update_profile(g.student, request.form)
                flash("Profile updated successfully.", "success")
        except ValidationError as exc:
            for message in exc.errors:
                flash(message, "danger")
        return redirect(url_for("student.profile"))
    return render_template("student/profile.html", stats=student_statistics(g.student.student_id))
