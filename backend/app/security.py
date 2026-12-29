"""Session-based authentication helpers, role decorators and CSRF protection."""
import hmac
import secrets
from functools import wraps

from flask import abort, current_app, flash, g, redirect, request, session, url_for

from .extensions import db
from .models import Admin, Student

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


# ---------------------------------------------------------------- sessions --
def login_student(student: Student) -> None:
    session.clear()                      # prevent session fixation
    session["role"] = "student"
    session["user_id"] = student.student_id
    session.permanent = True


def login_admin(admin: Admin) -> None:
    session.clear()
    session["role"] = "admin"
    session["user_id"] = admin.admin_id
    session.permanent = True


def logout() -> None:
    session.clear()


def load_current_user() -> None:
    """before_request hook: put the logged-in Student/Admin on ``g``."""
    g.student = g.admin = None
    role, user_id = session.get("role"), session.get("user_id")
    if role == "student":
        g.student = db.session.get(Student, user_id)
        if g.student is None or not g.student.is_active:
            session.clear()
            g.student = None
    elif role == "admin":
        g.admin = db.session.get(Admin, user_id)
        if g.admin is None:
            session.clear()


def student_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.get("student") is None:
            flash("Please log in as a student to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.get("admin") is None:
            flash("Administrator access required.", "warning")
            return redirect(url_for("auth.admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapper


def safe_next_url(default_endpoint: str) -> str:
    """Only allow relative redirect targets (prevents open-redirect attacks)."""
    target = request.args.get("next") or request.form.get("next")
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for(default_endpoint)


# -------------------------------------------------------------------- CSRF --
def csrf_token() -> str:
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def csrf_protect() -> None:
    """before_request hook: reject state-changing requests without a valid token."""
    if not current_app.config.get("CSRF_ENABLED", True) or request.method in SAFE_METHODS:
        return
    sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
    expected = session.get("_csrf", "")
    if not expected or not hmac.compare_digest(sent, expected):
        abort(400, description="The form has expired or is invalid. Please refresh the page and try again.")
