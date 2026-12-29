"""
Entry point.

    python backend/run.py            -> start the development server on http://127.0.0.1:5000
    python backend/run.py --init-db  -> create tables and load sample data, then exit
    python backend/run.py --reset-db -> DROP all tables, recreate and reseed, then exit
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402
from app.seed import seed_database  # noqa: E402

app = create_app()


def init_db(reset: bool = False) -> None:
    with app.app_context():
        if reset:
            db.drop_all()
        db.create_all()
        seed_database()
        print(f"Database ready ({db.engine.url.render_as_string(hide_password=True)}).")


if __name__ == "__main__":
    if "--init-db" in sys.argv or "--reset-db" in sys.argv:
        init_db(reset="--reset-db" in sys.argv)
    else:
        port = int(os.getenv("PORT", "5000"))
        app.run(host="127.0.0.1", port=port, debug=app.config.get("DEBUG", False))
