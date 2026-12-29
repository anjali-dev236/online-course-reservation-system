"""Jinja filters and globals used by the frontend templates."""
import os
from datetime import date, datetime

from flask import g

# Each category gets a consistent visual theme on course cards
CATEGORY_THEMES = {
    "Programming": ("#2547D0", "#5B7CFA"),
    "Data Science": ("#0F766E", "#2DD4BF"),
    "Web Development": ("#7C3AED", "#A78BFA"),
    "Cloud Computing": ("#0369A1", "#38BDF8"),
    "Cyber Security": ("#B91C1C", "#F87171"),
    "Design": ("#C2410C", "#FB923C"),
    "Business": ("#4D7C0F", "#A3E635"),
}
DEFAULT_THEME = ("#334155", "#94A3B8")

STATUS_BADGES = {
    "Available": "success", "Full": "danger", "Upcoming": "info",
    "Pending": "warning", "Confirmed": "success", "Cancelled": "muted", "Rejected": "danger",
    "Beginner": "success", "Intermediate": "warning", "Advanced": "danger",
}


def currency(value) -> str:
    try:
        amount = float(value or 0)
    except (TypeError, ValueError):
        return str(value)
    return "Free" if amount == 0 else f"₹{amount:,.0f}"


def fmt_date(value, fmt="%d %b %Y") -> str:
    if isinstance(value, (date, datetime)):
        return value.strftime(fmt)
    return value or ""


def fmt_datetime(value) -> str:
    return fmt_date(value, "%d %b %Y, %I:%M %p")


def category_gradient(name) -> str:
    start, end = CATEGORY_THEMES.get(name, DEFAULT_THEME)
    return f"linear-gradient(135deg, {start} 0%, {end} 100%)"


def badge(status) -> str:
    return STATUS_BADGES.get(status, "muted")


def register(app) -> None:
    app.jinja_env.filters.update(
        currency=currency, date=fmt_date, datetime=fmt_datetime, badge=badge,
        gradient=category_gradient,
    )

    @app.context_processor
    def inject_globals():
        return {
            "app_name": app.config.get("APP_NAME", "EduReserve"),
            "current_student": g.get("student"),
            "current_admin": g.get("admin"),
            "today": date.today(),
            "show_admin_demo": not os.getenv("ADMIN_PASSWORD") and os.getenv("FLASK_ENV") != "production",
        }
