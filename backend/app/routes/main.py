"""Public landing page."""
from flask import Blueprint, render_template

from ..models import Category, Course, CourseStatus, Student
from ..services.course_service import search_courses

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured = search_courses(status=CourseStatus.AVAILABLE, sort="seats").limit(6).all()
    categories = Category.query.order_by(Category.name).all()
    stats = {
        "courses": Course.query.count(),
        "students": Student.query.count(),
        "categories": len(categories),
        "instructors": Course.query.with_entities(Course.instructor_name).distinct().count(),
    }
    return render_template("index.html", featured=featured, categories=categories, stats=stats)
