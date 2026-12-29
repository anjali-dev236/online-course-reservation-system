# Exercise 8: Final Project Integration and Demonstration

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To integrate all modules of the Online Course Reservation System, set up and run the complete application with its MySQL database, demonstrate the main student and administrator workflows, and summarise the final test results.

---

## 1. Complete System Integration

The modules developed in the earlier phases were integrated **bottom-up**:

| Step | Integrated components | Verified by |
|---|---|---|
| 1 | Configuration (`config.py`, `.env`) + database models (`models.py`) + MySQL / SQLite | `--init-db` creates all 5 tables and seeds data; `/api/health` = connected |
| 2 | Models + services (auth, course, reservation, report, validators) | 36 unit tests, 29 white-box tests |
| 3 | Services + Flask blueprints + security layer (sessions, CSRF, roles) | 18 integration tests incl. the concurrency test |
| 4 | Blueprints + Jinja2 templates + CSS/JS front end | 8 system tests render every page (public, student, admin) |
| 5 | Front end + JSON API (live seat refresh) | IT-07, E2E scenario |
| 6 | Complete application in a real browser | Automated E2E scenario (15 checks) and 35 screenshots |

**Integrated request flow** (example: reserving a seat):

```text
Browser (detail.html + app.js confirm dialog)
   │  POST /courses/3/reserve  (csrf_token)
   ▼
security.csrf_protect → security.load_current_user → @student_required
   ▼
routes/courses.py::reserve → services/reservation_service.py::reserve_course
   ▼
SQLAlchemy ORM → PyMySQL → MySQL InnoDB  (UPDATE … WHERE available_seats > 0; INSERT reservation; COMMIT)
   ▼
302 → /reservations/<id>/confirmation → student/confirmation.html
```

## 2. Application Execution Instructions (Windows + VS Code)

### 2.1 Prerequisites

| Software | Download | Check |
|---|---|---|
| Python 3.10+ (3.11 recommended) | python.org (tick *Add python.exe to PATH*) | `python --version` |
| MySQL Server 8.0 + MySQL Workbench | dev.mysql.com/downloads/installer | `mysql --version` |
| Visual Studio Code + *Python* extension | code.visualstudio.com | — |
| Git (optional) | git-scm.com | `git --version` |

### 2.2 Open the project and create a virtual environment

1. *VS Code → File → Open Folder…* → select `online-course-reservation-system`.
2. *Terminal → New Terminal* (PowerShell) and run:

```bash
python -m venv venv
```

```bash
venv\Scripts\activate
```

```bash
pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again. Select the interpreter in VS Code: *Ctrl+Shift+P → Python: Select Interpreter → .\venv\Scripts\python.exe*.

### 2.3 Run

```bash
python backend/run.py
```

Open **http://127.0.0.1:5000** in the browser. Stop the server with *Ctrl + C*.

## 3. Database Setup

### Option A: MySQL (recommended, as specified)

1. Start the MySQL service (*Services → MySQL80 → Start*, or it starts automatically after installation).
2. Create the database, the application user, the tables, the views and the stored procedure. In a terminal:

```bash
mysql -u root -p < database/schema.sql
```

   (or open `database/schema.sql` in **MySQL Workbench** and click ⚡ *Execute*). The script creates `course_reservation_db` and the user `ocrs_user` with password `Ocrs@2026`. Change this password in the script before running it if you wish.

3. Load the sample data:

```bash
mysql -u root -p course_reservation_db < database/sample_data.sql
```

4. Configure the application. Copy `.env.example` to `.env` and set:

```text
FLASK_ENV=development
SECRET_KEY=<any long random string>
DB_HOST=localhost
DB_PORT=3306
DB_NAME=course_reservation_db
DB_USER=ocrs_user
DB_PASSWORD=Ocrs@2026
```

   Make sure the line `DATABASE_URL=...` is **absent or commented out**, because it overrides the MySQL settings.

5. *(Alternative to steps 2–3)* After creating an empty database and user, the application can create the tables and data itself:

```bash
python backend/run.py --init-db
```

6. Verify connectivity: open **http://127.0.0.1:5000/api/health**. The expected response is `{"database":"connected","engine":"mysql","status":"ok"}`.

### Option B: Quick demo without MySQL (fallback)

Put `DATABASE_URL=sqlite:///ocrs_demo.db` in `.env`, then run `python backend/run.py --init-db` and `python backend/run.py`. The same code runs on SQLite, which is useful if MySQL is unavailable during the examination (risk R-06).

### Reset the demo data at any time

```bash
python backend/run.py --reset-db
```

## 4. Demonstration Accounts

| Role | Login | Password |
|---|---|---|
| **Administrator** | `admin` (at `/admin/login`) | `Admin@123` |
| **Student** | `aarav.sharma@example.com` | `Student@123` |
| Student | `priya.verma@example.com` | `Student@123` |
| Student | `rohan.mehta@example.com` | `Student@123` |

Demo data (dates are relative to the day of seeding): 14 courses in 7 categories. REACT-210 is **Full** (2/2), DEVOPS-310 is **Upcoming**, SE-250 is **in progress** (started, so cancellation is closed), and the rest are open. There are 9 reservations in all four statuses.

## 5. Screenshots of All Important Pages

All screenshots below were captured automatically from the running application by `tools/capture_screenshots.py` (Microsoft Edge, 1366 px wide; mobile 390 px).

### 5.1 Public pages

![Landing page](../screenshots/01_landing_page.png)

*Screenshot 1: Landing page with hero search, live "filling fast" panel, featured courses, categories and call to action.*

![Course listing](../screenshots/02_course_listing.png)

*Screenshot 2: Course listing page with filter chips (category, level, duration, availability), sort and course cards with seat meters.*

![Search and filter](../screenshots/03_course_search_and_filter.png)

*Screenshot 3: Search "data" combined with the Beginner level filter returns exactly one course.*

### 5.2 Registration and login

![Registration validation](../screenshots/04_registration_validation_errors.png)

*Screenshot 4: Client-side validation highlights invalid name, e-mail, password (strength checklist) and mismatched confirmation.*

![Registration filled](../screenshots/05_registration_form_filled.png)

*Screenshot 5: Valid registration form with the password strength meter at full strength.*

![New student dashboard](../screenshots/06_new_student_dashboard.png)

*Screenshot 6: After registration the new student lands on an empty dashboard with recommendations.*

![Login failed](../screenshots/07_login_failed.png)

*Screenshot 7: Wrong password shows the generic error "Invalid email or password".*

![Student login](../screenshots/08_student_login.png)

*Screenshot 8: Sample student login (demo credentials shown on the page).*

![Student dashboard](../screenshots/09_student_dashboard.png)

*Screenshot 9: Student dashboard showing statistics, enrolled courses, recent activity and recommended courses.*

### 5.3 Course reservation demonstration

![Course details](../screenshots/10_course_details.png)

*Screenshot 10: Course details page (DSA-301) with all course attributes, live seat availability (30 of 30) and the Reserve button.*

![Reservation confirm dialog](../screenshots/11_reservation_confirm_dialog.png)

*Screenshot 11: Confirmation dialog before reserving.*

![Booking confirmation](../screenshots/12_booking_confirmation.png)

*Screenshot 12: Booking confirmation page with the unique reservation ID, course, student, schedule, amount and status Pending.*

![Course already reserved](../screenshots/13_course_already_reserved.png)

*Screenshot 13: The course now shows 29 of 30 seats, and the student sees "You have a pending reservation" instead of the reserve button (duplicate prevention in the UI).*

![Full course](../screenshots/14_full_course.png)

*Screenshot 14: Full-capacity restriction. REACT-210 has 0 seats, so the button is disabled with the message "All seats are taken".*

![Upcoming course](../screenshots/15_upcoming_course.png)

*Screenshot 15: An Upcoming course cannot be reserved yet.*

![My reservations](../screenshots/16_my_reservations.png)

*Screenshot 16: My Reservations, active tab, listing the new reservation with View and Cancel actions.*

### 5.4 Reservation cancellation demonstration

![Cancel dialog](../screenshots/17_cancel_confirm_dialog.png)

*Screenshot 17: Cancellation confirmation dialog (danger style).*

![After cancellation](../screenshots/18_after_cancellation.png)

*Screenshot 18: Success notification. The reservation leaves the active list and the seat is restored (30 of 30 again, verified by the script).*

![Reservation history](../screenshots/19_reservation_history.png)

*Screenshot 19: Reservation history tab (Cancelled / Rejected) showing the student's cancelled reservations with reservation and closing timestamps.*

![Student profile](../screenshots/20_student_profile.png)

*Screenshot 20: Profile management (personal details and change password).*

### 5.5 Administrator demonstration

![Admin login](../screenshots/21_admin_login.png)

*Screenshot 21: Sample administrator login.*

![Admin dashboard](../screenshots/22_admin_dashboard.png)

*Screenshot 22: Admin dashboard with statistics, pending-approval alert, recent reservations with one-click approve, seat availability monitor and category utilisation.*

![Course management](../screenshots/23_course_management.png)

*Screenshot 23: Course management table with seat meters, status and Edit/Delete actions.*

![Add course](../screenshots/24_add_course_form.png)

*Screenshot 24: Add course form (CYB-210 "Network Security Essentials", 25 seats).*

![Course created](../screenshots/25_course_created.png)

*Screenshot 25: The course was created successfully and appears in the list.*

![Edit course](../screenshots/26_edit_course.png)

*Screenshot 26: Editing the course capacity to 30 seats.*

![Delete course](../screenshots/27_delete_course_dialog.png)

*Screenshot 27: Delete confirmation dialog. The course was then deleted.*

![Student management](../screenshots/28_student_management.png)

*Screenshot 28: Student management showing registered students, active reservations and activate/deactivate actions.*

![Reservation management](../screenshots/29_reservation_management_pending.png)

*Screenshot 29: Reservation management filtered to Pending, with Approve / Reject actions and CSV export.*

![Reservation approved](../screenshots/30_reservation_approved.png)

*Screenshot 30: A pending reservation approved (status → Confirmed).*

![Reports](../screenshots/31_reports.png)

*Screenshot 31: Reports and statistics: utilisation, revenue, status breakdown, category performance and course occupancy.*

### 5.6 API, error handling and responsive design

![API health](../screenshots/32_api_health.png)

*Screenshot 32: `/api/health` confirms frontend → backend → database connectivity.*

![404](../screenshots/33_error_404.png)

*Screenshot 33: Custom 404 error page.*

| Mobile landing | Mobile course details |
|---|---|
| ![Mobile landing](../screenshots/34_mobile_landing.png) | ![Mobile details](../screenshots/35_mobile_course_details.png) |

*Screenshots 34–35: Responsive layout on a 390 px phone screen.*

## 6. Demonstration Script for the Viva (≈ 10 minutes)

| # | Action | What to point out |
|---|---|---|
| 1 | Open `/api/health` | Backend ↔ MySQL connectivity |
| 2 | Landing page → Browse → search "python", filter *Beginner* | Search, filters, live seat meter |
| 3 | Register a new student with a weak password, then a strong one | Client and server validation, password hashing |
| 4 | Log in as `aarav.sharma@example.com` | Session, dashboard statistics |
| 5 | Open DSA-301 → *Reserve my seat* → confirm | Confirmation dialog, unique RSV-ID, seats 30 → 29 |
| 6 | Open DSA-301 again | Duplicate prevention ("you have a pending reservation") |
| 7 | Open REACT-210 | Full-capacity restriction |
| 8 | My Reservations → Cancel | Cancellation dialog, seat restored |
| 9 | Log in as `admin` → Dashboard | Statistics, seat monitor |
| 10 | Courses → Add → Edit capacity → Delete | Course CRUD, capacity validation |
| 11 | Reservations → Pending → Approve / Reject | Approval workflow, seat release on reject |
| 12 | Reports → Download CSV | Reports |
| 13 | Terminal: `python -m pytest -q` | 156 automated tests pass |
| 14 | MySQL Workbench: `CALL sp_reserve_seat(1, 7, @r); SELECT @r;` | Transaction-safe procedure returns `FULL` |

## 7. Final Testing Summary

| Test level | Tool | Cases | Passed | Failed |
|---|---|---|---|---|
| Unit testing (Ex. 6) | Pytest | 36 cases / 39 executions | 39 | 0 |
| Integration + system testing (Ex. 6) | Pytest + Flask test client | 26 | 26 | 0 |
| Concurrency (last seat, 10 threads) | Pytest + threads (included above as IT-18) | 1 | 1 | 0 |
| White-box testing (Ex. 7) | Pytest + coverage | 29 | 29 | 0 |
| Black-box testing (Ex. 7) | Pytest | 62 | 62 | 0 |
| **Total automated** | | **156** | **156** | **0** |
| End-to-end in real browser | Playwright + Microsoft Edge | 15 checks | 15 | 0 |
| Code coverage (statement + branch) | pytest-cov | — | **93%** | — |

**Validation checklist (Part 8 of the brief):**

| # | Check | Evidence | Result |
|---|---|---|---|
| 1 | Project runs | Server started on port 5000; all pages render (ST-02/03/05) | ✔ |
| 2 | Main workflows | E2E scenario: register, login, reserve, cancel, admin CRUD, approve | ✔ |
| 3 | Frontend ↔ backend connectivity | Forms, fetch() to `/api/courses/<id>/availability` (IT-07) | ✔ |
| 4 | Database connectivity | `/api/health` = connected (E2E check) | ✔ |
| 5 | Registration and authentication | UT-01..10, IT-01..04 | ✔ |
| 6 | Course reservation | UT-24, IT-08, E2E | ✔ |
| 7 | Duplicate reservation prevention | UT-27, IT-10, WB-P6 | ✔ |
| 8 | Full-capacity restriction | UT-29, IT-09, BB-BV19, E2E | ✔ |
| 9 | Cancellation | UT-30..33, IT-11, E2E | ✔ |
| 10 | Admin operations | IT-12..16, ST-05..08, E2E | ✔ |
| 11 | Automated tests | 156/156 | ✔ |
| 12 | Errors fixed | DEF-001..004 closed (Ex. 2 §24) | ✔ |

Raw evidence files: `tests/reports/pytest_output.txt`, `tests/reports/junit.xml`, `tests/reports/coverage_html/index.html`, `screenshots/e2e_results.txt`.

## 8. Project Conclusion

The Online Course Reservation System (EduReserve) was developed through the full software engineering life-cycle:

- **Problem statement and feasibility** (Ex. 1) established the need and viability.
- **SRS** (Ex. 2) defined 41 functional and 20 non-functional requirements with unique IDs, and the **design** (Ex. 2, 5) turned them into a layered architecture, a 3NF MySQL database and 15 consistent Draw.io diagrams.
- **SCM and risk management** (Ex. 3) put the work under version control and addressed the critical risks, most importantly double-booking of the last seat, through design decisions that were later proven by tests.
- **Implementation** delivered a modern, responsive web application with secure authentication, atomic reservations, duplicate prevention, cancellation with seat restoration, an admin dashboard and reports.
- **Testing** (Ex. 6, 7, 8) applied unit, integration, white-box and black-box techniques. All 156 automated tests and all 15 end-to-end browser checks pass with 93% code coverage.

The product meets its objectives (OBJ-1 to OBJ-8). It can be installed and run on a laptop, demonstrated in the practical examination and explained using the accompanying documentation.

## 9. Future Enhancements

1. **Online payments** (Razorpay / Stripe test mode) with automatic confirmation on successful payment, plus refunds on cancellation.
2. **E-mail / SMS notifications** for booking, approval, rejection and reminders before the course starts.
3. **Waiting list:** when a full course has a cancellation, automatically offer the seat to the first student in the queue.
4. **Instructor portal** to view enrolled students, take attendance and upload materials.
5. **Course ratings and reviews**, and personalised recommendations based on history.
6. **Certificates** generated as PDF after course completion.
7. **Analytics dashboard** with charts of demand trends and revenue forecasts.
8. **REST API with token authentication** and a mobile app (Flutter / React Native).
9. **Social login (OAuth 2.0)** and two-factor authentication for administrators.
10. **Cloud deployment** with Docker, CI/CD through GitHub Actions, HTTPS and automated database backups.
11. **Multi-institute (multi-tenant)** support and role-based permissions for several admin levels.
12. **Accessibility audit (WCAG 2.1 AA)** and multi-language support (English/Hindi).
