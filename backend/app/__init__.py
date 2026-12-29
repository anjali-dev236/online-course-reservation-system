"""
Application factory for the Online Course Reservation System.

Layers:  frontend (Jinja templates + static assets)
      -> routes (Flask blueprints, HTTP handling)
      -> services (business rules)
      -> models (SQLAlchemy ORM)
      -> MySQL database
"""
import os

from flask import Flask, render_template

from .config import CONFIG_BY_NAME, PROJECT_ROOT
from .extensions import db
from .security import csrf_protect, csrf_token, load_current_user


def create_app(config_name: str | None = None, **overrides) -> Flask:
    config_name = config_name or os.getenv("FLASK_ENV", "development")
    app = Flask(
        __name__,
        template_folder=str(PROJECT_ROOT / "frontend" / "templates"),
        static_folder=str(PROJECT_ROOT / "frontend" / "static"),
    )
    app.config.from_object(CONFIG_BY_NAME.get(config_name, CONFIG_BY_NAME["development"]))
    app.config.update(overrides)

    db.init_app(app)

    from .routes.admin import admin_bp
    from .routes.api import api_bp
    from .routes.auth import auth_bp
    from .routes.courses import courses_bp
    from .routes.main import main_bp
    from .routes.student import student_bp

    for blueprint in (main_bp, auth_bp, courses_bp, student_bp, admin_bp, api_bp):
        app.register_blueprint(blueprint)

    app.before_request(load_current_user)
    app.before_request(csrf_protect)

    from . import template_helpers
    template_helpers.register(app)
    app.jinja_env.globals["csrf_token"] = csrf_token

    _register_error_handlers(app)
    _register_cli(app)
    return app


def _register_error_handlers(app: Flask) -> None:
    def render_error(code, title, message):
        return render_template("errors/error.html", code=code, title=title, message=message), code

    @app.errorhandler(400)
    def bad_request(err):
        return render_error(400, "Bad request", getattr(err, "description", "Invalid request."))

    @app.errorhandler(403)
    def forbidden(err):
        return render_error(403, "Access denied", "You do not have permission to view this page.")

    @app.errorhandler(404)
    def not_found(err):
        return render_error(404, "Page not found", "The page you are looking for does not exist or has moved.")

    @app.errorhandler(500)
    def server_error(err):
        db.session.rollback()
        return render_error(500, "Something went wrong", "An unexpected error occurred. Please try again.")


def _register_cli(app: Flask) -> None:
    @app.cli.command("init-db")
    def init_db_command():
        """Create all tables and load sample data."""
        from .seed import seed_database
        db.create_all()
        seed_database()
        print("Database initialised with sample data.")
