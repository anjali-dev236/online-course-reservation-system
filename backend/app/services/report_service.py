"""Aggregate statistics for the student and admin dashboards and reports page."""
from decimal import Decimal

from sqlalchemy import func

from ..extensions import db
from ..models import (Category, Course, CourseStatus, Reservation, ReservationStatus,
                      Student)


def admin_statistics() -> dict:
    status_counts = dict(
        db.session.query(Reservation.status, func.count(Reservation.reservation_id))
        .group_by(Reservation.status).all()
    )
    total_seats = db.session.query(func.coalesce(func.sum(Course.max_seats), 0)).scalar()
    free_seats = db.session.query(func.coalesce(func.sum(Course.available_seats), 0)).scalar()
    revenue = db.session.query(func.coalesce(func.sum(Reservation.amount), 0)).filter(
        Reservation.status == ReservationStatus.CONFIRMED).scalar()
    return {
        "students": Student.query.count(),
        "courses": Course.query.count(),
        "available_courses": Course.query.filter_by(status=CourseStatus.AVAILABLE).count(),
        "full_courses": Course.query.filter_by(status=CourseStatus.FULL).count(),
        "upcoming_courses": Course.query.filter_by(status=CourseStatus.UPCOMING).count(),
        "reservations": sum(status_counts.values()),
        "pending": status_counts.get(ReservationStatus.PENDING, 0),
        "confirmed": status_counts.get(ReservationStatus.CONFIRMED, 0),
        "cancelled": status_counts.get(ReservationStatus.CANCELLED, 0),
        "rejected": status_counts.get(ReservationStatus.REJECTED, 0),
        "total_seats": int(total_seats),
        "booked_seats": int(total_seats) - int(free_seats),
        "utilisation": round((int(total_seats) - int(free_seats)) * 100 / total_seats) if total_seats else 0,
        "revenue": Decimal(revenue or 0),
    }


def category_report() -> list[dict]:
    """Courses, seats and active reservations per category."""
    rows = []
    for category in Category.query.order_by(Category.name).all():
        courses = category.courses
        max_seats = sum(c.max_seats for c in courses)
        booked = sum(c.booked_seats for c in courses)
        rows.append({
            "name": category.name,
            "courses": len(courses),
            "max_seats": max_seats,
            "booked": booked,
            "utilisation": round(booked * 100 / max_seats) if max_seats else 0,
        })
    return rows


def course_occupancy(limit=None) -> list[Course]:
    query = Course.query.order_by((Course.max_seats - Course.available_seats).desc(), Course.title)
    return query.limit(limit).all() if limit else query.all()


def recent_reservations(limit=8):
    return Reservation.query.order_by(Reservation.reserved_at.desc(),
                                      Reservation.reservation_id.desc()).limit(limit).all()


def student_statistics(student_id: int) -> dict:
    base = Reservation.query.filter_by(student_id=student_id)
    spent = db.session.query(func.coalesce(func.sum(Reservation.amount), 0)).filter(
        Reservation.student_id == student_id,
        Reservation.status == ReservationStatus.CONFIRMED).scalar()
    return {
        "active": base.filter(Reservation.status.in_(ReservationStatus.ACTIVE)).count(),
        "confirmed": base.filter_by(status=ReservationStatus.CONFIRMED).count(),
        "pending": base.filter_by(status=ReservationStatus.PENDING).count(),
        "cancelled": base.filter(Reservation.status.in_(
            (ReservationStatus.CANCELLED, ReservationStatus.REJECTED))).count(),
        "total": base.count(),
        "spent": Decimal(spent or 0),
    }
