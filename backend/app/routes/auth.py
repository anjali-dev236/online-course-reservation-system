"""Registration, login and logout for students and administrators."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..security import login_admin, login_student, logout, safe_next_url
from ..services import AuthenticationError, ValidationError
from ..services.auth_service import authenticate_admin, authenticate_student, register_student

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.student:
        return redirect(url_for("student.dashboard"))
    form = {}
    if request.method == "POST":
        form = request.form.to_dict()
        try:
            student = register_student(form)
        except ValidationError as exc:
            for message in exc.errors:
                flash(message, "danger")
            form.pop("password", None)
            form.pop("confirm_password", None)
            return render_template("auth/register.html", form=form), 422
        login_student(student)
        flash(f"Welcome to EduReserve, {student.full_name.split()[0]}! Your account has been created.", "success")
        return redirect(url_for("student.dashboard"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.student:
        return redirect(url_for("student.dashboard"))
    email = ""
    if request.method == "POST":
        email = request.form.get("email", "")
        try:
            student = authenticate_student(email, request.form.get("password", ""))
        except AuthenticationError as exc:
            flash(str(exc), "danger")
            return render_template("auth/login.html", email=email), 401
        login_student(student)
        flash(f"Welcome back, {student.full_name.split()[0]}!", "success")
        return redirect(safe_next_url("student.dashboard"))
    return render_template("auth/login.html", email=email)


@auth_bp.route("/logout", methods=["POST"])
def logout_view():
    logout()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if g.admin:
        return redirect(url_for("admin.dashboard"))
    username = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        try:
            admin = authenticate_admin(username, request.form.get("password", ""))
        except AuthenticationError as exc:
            flash(str(exc), "danger")
            return render_template("auth/admin_login.html", username=username), 401
        login_admin(admin)
        flash(f"Signed in as administrator {admin.full_name}.", "success")
        return redirect(safe_next_url("admin.dashboard"))
    return render_template("auth/admin_login.html", username=username)
