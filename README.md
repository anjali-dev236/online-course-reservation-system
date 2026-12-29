# EduReserve: Online Course Reservation System

A complete web application in which students browse courses, check **live seat availability**, **reserve** and **cancel** seats, and administrators manage courses, students and reservations. It was built as a Software Engineering practical project, with full documentation for all 8 exercises.

**Stack:** Python 3.11 · Flask 3 · Flask-SQLAlchemy · MySQL 8 (PyMySQL) · HTML5/CSS3/JavaScript (Jinja2) · Pytest · Draw.io

| Highlights | |
|---|---|
| Transaction-safe booking | Atomic `UPDATE … WHERE available_seats > 0`: the last seat can never be double-booked (verified with 10 concurrent threads) |
| Duplicate prevention | Service check + database `UNIQUE(active_key)`, while keeping full history |
| Security | PBKDF2 password hashing, session auth, role-based access, CSRF tokens, safe redirects, `.env` secrets |
| Tests | **156 automated tests, all passing, 93% coverage**, plus a 15-step end-to-end browser scenario |
| Design | 15 editable Draw.io diagrams (architecture, DFD 0/1/2, use case, class, sequence, activity, ER, schema, state, CFG, Git flow) |

---

## 1. Quick start (Windows + VS Code)

1. Open the folder in **VS Code**, then *Terminal → New Terminal*, and run:

```bash
python -m venv venv
```

```bash
venv\Scripts\activate
```

```bash
pip install -r requirements.txt
```

2. **Set up MySQL** (MySQL Server 8.0 must be installed and running):

```bash
mysql -u root -p < database/schema.sql
```

```bash
mysql -u root -p course_reservation_db < database/sample_data.sql
```

   `schema.sql` creates the database `course_reservation_db` and the user `ocrs_user` / `Ocrs@2026` (you can change the password inside the script first). You can also open both files in **MySQL Workbench** and click *Execute*.

3. **Configure:** copy `.env.example` to `.env` and fill in the MySQL values:

```text
SECRET_KEY=any-long-random-string
DB_HOST=localhost
DB_PORT=3306
DB_NAME=course_reservation_db
DB_USER=ocrs_user
DB_PASSWORD=Ocrs@2026
```

4. **Run:**

```bash
python backend/run.py
```

   Open http://127.0.0.1:5000. Check http://127.0.0.1:5000/api/health: it should show `"database":"connected","engine":"mysql"`.

   In VS Code you can also press **F5** and choose *Run EduReserve (Flask)*.

### No MySQL available? (demo fallback)

Put `DATABASE_URL=sqlite:///ocrs_demo.db` in `.env`, then run:

```bash
python backend/run.py --init-db
```

```bash
python backend/run.py
```

### Other commands

| Command | Purpose |
|---|---|
| `python backend/run.py --init-db` | Create tables + load demo data (if empty) in the configured DB |
| `python backend/run.py --reset-db` | **Drop** all tables, recreate and reseed (fresh demo) |
| `python -m pytest` | Run all 156 tests |
| `python -m pytest --cov=backend/app --cov-branch --cov-report=html:tests/reports/coverage_html` | Tests + coverage report |
| `python -m pytest -m unit` / `integration` / `whitebox` / `blackbox` | Run one category |
| `python tools/capture_screenshots.py` | End-to-end demo in Edge + screenshots (server must be running) |
| `python diagrams/src/generate_diagrams.py` | Regenerate `.drawio` + `.svg` diagrams |
| `python tools/build_docs.py` | Build the documentation as HTML and PDF |

## 2. Demo accounts

| Role | Login | Password |
|---|---|---|
| Administrator (`/admin/login`) | `admin` | `Admin@123` |
| Student | `aarav.sharma@example.com` | `Student@123` |
| Student | `priya.verma@example.com` | `Student@123` |
| Student | `rohan.mehta@example.com` | `Student@123` |

These are sample accounts for the demo data only.

## 3. Features

**Student:** register (with validation and a strength meter), login/logout, profile and password change, dashboard, browse/search/filter/sort courses, course details with live seats, reserve with confirmation dialog, unique reservation ID and printable confirmation, cancel (before start date), active reservations and history.

**Administrator:** dashboard statistics and seat monitor, add/edit/delete courses (capacity rules), student list with activate/deactivate, reservation list with approve/reject and filters, reports and CSV export.

**Business rules:** no duplicate active reservation; no reservation when full, Upcoming or ended; seat count updated atomically; cancellation and rejection restore the seat; Full ↔ Available status maintained automatically.

## 4. Project structure

```text
backend/        Flask app: config, models, security, routes/ (6 blueprints), services/ (business logic), run.py
frontend/       templates/ (Jinja2 pages) and static/ (style.css, app.js)
database/       schema.sql, sample_data.sql, useful_queries.sql (MySQL 8)
tests/          unit/, integration/, whitebox/, blackbox/, conftest.py, reports/
diagrams/       drawio/ (editable), svg/ + png/ (rendered), src/ (generator)
documentation/  Exercise 1-8 practical documents (.md) + html/ + pdf/
screenshots/    35 application screenshots + drawio/ editor screenshots
tools/          capture_screenshots.py, drawio_editor_screenshots.py, build_docs.py
```

## 5. Documentation (practical file)

| Exercise | File |
|---|---|
| Overview, assumptions | `documentation/00_Project_Overview.md` |
| 1. Problem statement | `documentation/Exercise_1_Problem_Statement.md` |
| 2. SRS, design, testing-phase documents | `documentation/Exercise_2_SRS_Design_and_Testing.md` |
| 3A. Software configuration management | `documentation/Exercise_3A_Software_Configuration_Management.md` |
| 3B. Risk management | `documentation/Exercise_3B_Risk_Management.md` |
| 4. CASE tool study (Draw.io) | `documentation/Exercise_4_CASE_Tool_Study_Drawio.md` |
| 5. Design using CASE tool | `documentation/Exercise_5_Design_Using_CASE_Tool.md` |
| 6. Unit and integration testing | `documentation/Exercise_6_Unit_and_Integration_Testing.md` |
| 7. White-box and black-box testing | `documentation/Exercise_7_White_Box_and_Black_Box_Testing.md` |
| 8. Integration and demonstration | `documentation/Exercise_8_Integration_and_Demonstration.md` |

Printable versions are in `documentation/pdf/` (one PDF per exercise plus the combined `Complete_Practical_File.pdf`), and browsable versions in `documentation/html/`.

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `venv\Scripts\activate` is blocked | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `Access denied for user` | Check `DB_USER` / `DB_PASSWORD` in `.env`; re-run `schema.sql` as root |
| `Unknown database 'course_reservation_db'` | Run `database/schema.sql` first |
| `cryptography package is required` | `pip install -r requirements.txt` (it is included) |
| App still uses SQLite | Remove the `DATABASE_URL=` line from `.env` |
| Port 5000 is busy | `set PORT=5050` then run again |
| "The form has expired" (400) | Refresh the page (the CSRF token is renewed when the session restarts) |

## 7. Deploy online

`render.yaml` deploys the site on Render's free plan (New > Blueprint > pick this repository). Render asks for `ADMIN_PASSWORD`, the password for the online administrator account. The free server sleeps when idle, and its demo data resets whenever it restarts.
