# Exercise 2: Software Requirement Specification, Design Documents and Testing-Phase Documents

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To prepare an IEEE 830-style Software Requirement Specification (SRS), the Software Design Document (SDD) and the testing-phase documents for the Online Course Reservation System.

---

# PART A: SOFTWARE REQUIREMENT SPECIFICATION (SRS)

*Prepared in accordance with IEEE Std 830-1998 / ISO/IEC/IEEE 29148 recommended practice.*

| Document | SRS for Online Course Reservation System |
|---|---|
| Version | 1.0 |
| Status | Baselined (CI-DOC-02) |
| Prepared by | Development team (student) |

## 1. Introduction

### 1.1 Purpose

This SRS specifies the functional and non-functional requirements of the **Online Course Reservation System (EduReserve)**. It is the agreed basis for design, implementation and testing. Its intended readers are the developer, the tester, the project guide/evaluator and the institute administrators who will accept the system.

### 1.2 Scope

EduReserve is a web application that lets **students** browse a course catalogue, check live seat availability, reserve and cancel seats and view their reservation history. It lets **administrators** manage courses, students and reservations and obtain reports. The system enforces seat capacity, prevents duplicate reservations and handles concurrent bookings safely. Online payment, notifications and waiting lists are excluded (see Exercise 1 §8).

### 1.3 Definitions, Acronyms and Abbreviations

| Term | Definition |
|---|---|
| OCRS | Online Course Reservation System |
| Student | A registered learner who can reserve seats |
| Visitor | An unauthenticated user browsing the public catalogue |
| Administrator (Admin) | Staff member who manages courses, students and reservations |
| Course | An instructor-led programme with fixed dates and limited seats |
| Seat / Capacity | One place in a course / the maximum number of places (`max_seats`) |
| Available seats | Capacity minus active reservations (`available_seats`) |
| Reservation | A student's claim on one seat in one course |
| Active reservation | A reservation in status *Pending* or *Confirmed* (it occupies a seat) |
| Reservation ID | Unique human-readable code, format `RSV-YYYYMMDD-XXXXXX` |
| CRUD | Create, Read, Update, Delete |
| CSRF | Cross-Site Request Forgery |
| ORM | Object Relational Mapper (SQLAlchemy) |
| PBKDF2 | Password-Based Key Derivation Function 2 (password hashing) |
| 3NF | Third Normal Form |
| API | Application Programming Interface (JSON endpoints under `/api`) |
| UI | User Interface |

### 1.4 References

1. IEEE Std 830-1998, *Recommended Practice for Software Requirements Specifications*.
2. Exercise 1: Problem Statement of the Online Course Reservation System.
3. Flask 3 documentation (flask.palletsprojects.com); SQLAlchemy 2 documentation; MySQL 8.0 Reference Manual.
4. OWASP Top 10 Web Application Security Risks.

### 1.5 Overview

Section 2 gives the overall description. Section 3 lists the specific functional and non-functional requirements with unique IDs. Sections 4–7 cover external interfaces, database requirements, use cases, and assumptions and dependencies. Part B contains the design documents and Part C the testing-phase documents.

## 2. Overall Description

### 2.1 Product Perspective

EduReserve is a new, self-contained product that replaces a manual enrolment process. It follows a **three-tier client–server architecture**:

- **Presentation tier:** web browser rendering HTML5/CSS3 pages with JavaScript for validation, dialogs and live seat checks.
- **Application tier:** a Python Flask application organised into blueprints (HTTP layer) and services (business logic).
- **Data tier:** a MySQL 8 relational database accessed through SQLAlchemy ORM and the PyMySQL driver.

![Figure 1: System Architecture](../diagrams/svg/01_system_architecture.svg)

*Figure 1: System architecture of EduReserve (see Exercise 5 for a full explanation).*

### 2.2 Product Functions

1. Student registration, authentication and profile management.
2. Course catalogue: listing, search, filters, sorting, pagination and details.
3. Live seat availability (server-rendered and through the JSON API).
4. Seat reservation with duplicate and overbooking prevention and a unique ID.
5. Booking confirmation and reservation history.
6. Reservation cancellation with seat restoration.
7. Administrator dashboard with statistics.
8. Course management (add, edit, delete) with capacity rules.
9. Student management (view, activate/deactivate).
10. Reservation management (approve, reject, filter, search).
11. Reports and CSV export.

### 2.3 User Characteristics

| User class | Characteristics | Technical expertise | Frequency |
|---|---|---|---|
| Visitor | Prospective learner exploring courses | Basic web browsing | Occasional |
| Student | College/working learner, 17–40 years | Comfortable with online booking sites | Several times per term |
| Administrator | Institute office staff | Basic computer literacy; trained on the dashboard in under an hour | Daily |

### 2.4 Operating Environment

- **Server:** Windows 10/11, Linux or macOS; Python 3.10+; MySQL Server 8.0 (InnoDB).
- **Client:** any modern browser (Chrome, Edge, Firefox, Safari; latest two versions) on a desktop, tablet or mobile phone (≥ 360 px wide).
- **Network:** HTTP(S) over LAN or the internet. The demo runs on `localhost:5000`.

### 2.5 Design and Implementation Constraints

| ID | Constraint |
|---|---|
| CON-1 | The back end must be written in Python using the Flask framework. |
| CON-2 | The database must be MySQL, accessed through Flask-SQLAlchemy. |
| CON-3 | Secrets (secret key, DB password) must come from environment variables (`.env`), never from source code. |
| CON-4 | Passwords must be hashed. Plain text must never be stored or logged. |
| CON-5 | All state-changing operations must use HTTP POST with a CSRF token. |
| CON-6 | The system must run offline on a single laptop for the practical examination (no CDN is required for functionality). |
| CON-7 | The code must be versioned in Git following the SCM plan (Exercise 3A). |

## 3. Specific Requirements

Priority: **H** = High (must have), **M** = Medium (should have), **L** = Low (could have).

### 3.1 Functional Requirements

#### 3.1.1 Student Module

| ID | Requirement | Priority |
|---|---|---|
| FR-STU-01 | The system shall allow a visitor to register by providing full name, e-mail, optional mobile number, password and password confirmation. | H |
| FR-STU-02 | The system shall validate registration data: name 3–100 letters; valid e-mail ≤ 120 characters; mobile number of 10 digits starting 6–9 (optional); password 8–64 characters with upper-case, lower-case, digit and special character; confirmation matching. | H |
| FR-STU-03 | The system shall reject registration with an e-mail address that is already registered (case-insensitive). | H |
| FR-STU-04 | The system shall authenticate a student by e-mail and password and start a session. Invalid credentials shall produce the generic message "Invalid email or password." | H |
| FR-STU-05 | The system shall prevent login for accounts deactivated by the administrator. | M |
| FR-STU-06 | The system shall allow a logged-in student to log out, which destroys the session. | H |
| FR-STU-07 | The system shall allow a student to update their full name and mobile number, and to change their password after supplying the current password. | M |
| FR-STU-08 | The system shall show a student dashboard with counts of active, confirmed and pending reservations, the amount invested, enrolled courses, recent activity and recommended courses. | M |

#### 3.1.2 Course Module

| ID | Requirement | Priority |
|---|---|---|
| FR-CRS-01 | The system shall list all courses as cards showing code, name, category, instructor, level, duration, start date, fee, seat meter and status. | H |
| FR-CRS-02 | The system shall search courses by partial, case-insensitive match on name, code, instructor or category name. | H |
| FR-CRS-03 | The system shall filter courses by category, level (Beginner/Intermediate/Advanced), duration (≤4, 5–8, ≥9 weeks) and status (Available/Full/Upcoming), in any combination with search. | H |
| FR-CRS-04 | The system shall sort results by start date, seats available, fee (ascending/descending), name or newest, and paginate them (9 per page). | L |
| FR-CRS-05 | The system shall display complete course details: course ID, name, description, instructor, category, duration, fee, level, maximum seats, available seats, start date, end date and status. | H |
| FR-CRS-06 | The system shall display live seat availability and refresh it from the server API every 15 s and on demand ("Check seats"). | M |
| FR-CRS-07 | The system shall derive course status automatically: *Full* when available seats = 0, *Available* otherwise, unless the administrator has marked the course *Upcoming*. | H |

#### 3.1.3 Reservation Module

| ID | Requirement | Priority |
|---|---|---|
| FR-RES-01 | The system shall allow only a logged-in student to reserve a seat. Unauthenticated users shall be redirected to login. | H |
| FR-RES-02 | The system shall ask the student to confirm the reservation in a dialog before submitting it. | M |
| FR-RES-03 | The system shall reject a reservation if the course does not exist, is *Upcoming* or has already ended. | H |
| FR-RES-04 | The system shall prevent a student from holding more than one active reservation for the same course (duplicate prevention). | H |
| FR-RES-05 | The system shall prevent a reservation when no seat is available (full-capacity restriction). | H |
| FR-RES-06 | On a successful reservation the system shall decrement available seats by exactly one in the same database transaction. Concurrent requests for the last seat shall result in exactly one success. | H |
| FR-RES-07 | The system shall generate a unique reservation ID (`RSV-YYYYMMDD-XXXXXX`) and record the reservation timestamp, amount and status *Pending*. | H |
| FR-RES-08 | The system shall display a booking confirmation page showing the reservation ID and the course, student, schedule, amount and status, with a print option. | H |
| FR-RES-09 | The system shall allow a student to cancel their own Pending or Confirmed reservation before the course start date, after a confirmation dialog. | H |
| FR-RES-10 | On cancellation the system shall set the status to *Cancelled*, record the cancellation timestamp and restore one seat (status Full → Available). | H |
| FR-RES-11 | The system shall allow a student to re-book a course after cancelling. | M |
| FR-RES-12 | The system shall show each student their reservations in tabs: Active, Cancelled/Rejected and Full history. | M |

#### 3.1.4 Administrator Module

| ID | Requirement | Priority |
|---|---|---|
| FR-ADM-01 | The system shall authenticate administrators by username and password through a separate admin login. | H |
| FR-ADM-02 | The system shall restrict all `/admin` pages to authenticated administrators. | H |
| FR-ADM-03 | The system shall display an admin dashboard with total students, courses (open/full/upcoming), reservations (confirmed/pending), confirmed revenue, seat utilisation, recent reservations, a seat availability monitor and category statistics. | H |
| FR-ADM-04 | The system shall allow the administrator to add a course with validated fields: unique course code, name, description (≥ 20 characters), instructor, category, duration 1–52 weeks, fee ≥ 0, level, capacity 1–500, start/end dates (end ≥ start) and status. | H |
| FR-ADM-05 | The system shall allow the administrator to edit a course. Capacity shall not be reduced below the number of active reservations, and available seats shall be recalculated. | H |
| FR-ADM-06 | The system shall allow the administrator to delete a course after confirmation, unless it has active reservations. | H |
| FR-ADM-07 | The system shall list registered students with search, show each student's reservation history and allow activation/deactivation. | M |
| FR-ADM-08 | The system shall list all reservations with filters (status, course) and search (reservation ID, student, course). | H |
| FR-ADM-09 | The system shall allow the administrator to approve a Pending reservation (→ Confirmed) or reject a Pending/Confirmed reservation (→ Rejected, seat restored) with optional remarks. | H |
| FR-ADM-10 | The system shall provide reports (status breakdown, category performance, course occupancy) and a CSV export of all reservations. | M |

#### 3.1.5 System / API

| ID | Requirement | Priority |
|---|---|---|
| FR-SYS-01 | The system shall expose `GET /api/courses` (search/filter) and `GET /api/courses/<id>/availability` returning JSON. | M |
| FR-SYS-02 | The system shall expose `GET /api/health` reporting database connectivity. | L |
| FR-SYS-03 | The system shall show user-friendly error pages for 400, 403, 404 and 500 errors. | M |
| FR-SYS-04 | The system shall show success, error, warning and information notifications (toasts) after every user action. | M |

### 3.2 Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-PERF-01 | Performance | 95% of page requests shall complete within 2 s with 100 concurrent users on recommended hardware. |
| NFR-PERF-02 | Performance | The seat availability API shall respond within 500 ms. |
| NFR-PERF-03 | Performance | Frequently filtered columns (title, category, level, status, student, course) shall be indexed. |
| NFR-REL-01 | Reliability | `available_seats` shall always satisfy 0 ≤ available ≤ capacity (enforced by a database CHECK constraint). |
| NFR-REL-02 | Reliability | Reservation and cancellation shall be atomic: either all changes commit or none do. |
| NFR-REL-03 | Reliability | Under concurrent requests the system shall never allocate more seats than capacity (verified by test IT-18). |
| NFR-SEC-01 | Security | Passwords shall be stored as salted PBKDF2-SHA256 hashes. |
| NFR-SEC-02 | Security | All database access shall use parameterised queries through the ORM (SQL-injection protection). |
| NFR-SEC-03 | Security | All template output shall be auto-escaped (XSS protection). |
| NFR-SEC-04 | Security | All POST forms shall carry a per-session CSRF token. |
| NFR-SEC-05 | Security | Session cookies shall be HttpOnly and SameSite=Lax. Sessions expire after 2 h. The session is regenerated at login. |
| NFR-SEC-06 | Security | Redirect targets after login shall be restricted to relative paths (no open redirect). |
| NFR-SEC-07 | Security | A student shall only view or cancel their own reservations. |
| NFR-USE-01 | Usability | The UI shall be responsive from 360 px to 1920 px wide. |
| NFR-USE-02 | Usability | Irreversible actions (reserve, cancel, delete, reject, deactivate) shall require confirmation. |
| NFR-USE-03 | Usability | Form errors shall be shown next to the field (client side) and as notifications (server side). |
| NFR-MNT-01 | Maintainability | Code shall follow a layered architecture with separate routes, services and models, and shall be commented. |
| NFR-MNT-02 | Maintainability | Automated tests shall cover at least 80% of statements (achieved: 93%). |
| NFR-PORT-01 | Portability | The system shall run on Windows, Linux and macOS without code changes. |
| NFR-AVL-01 | Availability | The system shall target 99% uptime during enrolment periods. |

## 4. External Interface Requirements

### 4.1 User Interfaces

The application provides the following screens (designs are shown in Part B §16 and the screenshots in Exercise 8):

| Screen | URL | Users |
|---|---|---|
| Landing page | `/` | All |
| Course listing (search & filters) | `/courses/` | All |
| Course details | `/courses/<id>` | All |
| Login / Registration | `/login`, `/register` | Visitor |
| Student dashboard | `/dashboard` | Student |
| Reservation confirmation | `/reservations/<id>/confirmation` | Student |
| My reservations | `/my-reservations` | Student |
| Profile | `/profile` | Student |
| Admin login | `/admin/login` | Admin |
| Admin dashboard | `/admin/` | Admin |
| Course management / form | `/admin/courses`, `/admin/courses/new`, `/admin/courses/<id>/edit` | Admin |
| Student management | `/admin/students` | Admin |
| Reservation management | `/admin/reservations` | Admin |
| Reports | `/admin/reports` | Admin |

### 4.2 Hardware Interfaces

No special hardware is required. The system interacts with standard input devices (keyboard, mouse, touch) through the browser.

### 4.3 Software Interfaces

| Interface | Description |
|---|---|
| MySQL 8.0 | Through SQLAlchemy ORM and the PyMySQL driver over TCP port 3306; connection string assembled from `DB_*` environment variables. |
| Web browser | HTTP/1.1; HTML5, CSS3, ES5+ JavaScript (`fetch`). |
| Operating system | File system for configuration (`.env`) and logs. |

### 4.4 Communication Interfaces

- HTTP (HTTPS in production) between browser and server; form posts use `application/x-www-form-urlencoded`.
- JSON API: `GET /api/courses?q=&category=&level=&duration=&status=&limit=`, `GET /api/courses/<id>/availability`, `GET /api/health`.

Sample response from `/api/courses/1/availability`:

```json
{"course_id": 1, "available_seats": 39, "max_seats": 40, "status": "Available", "reservable": true}
```

## 5. Database Requirements

| ID | Requirement |
|---|---|
| DB-01 | The database shall contain five tables: `categories`, `students`, `admins`, `courses`, `reservations` (3NF). |
| DB-02 | Every table shall have an auto-increment integer primary key. |
| DB-03 | `students.email`, `admins.username`, `admins.email`, `categories.name`, `courses.course_code` and `reservations.reservation_code` shall be UNIQUE. |
| DB-04 | `courses.category_id` → `categories` (ON DELETE RESTRICT); `reservations.student_id` → `students` and `reservations.course_id` → `courses` (ON DELETE CASCADE). |
| DB-05 | CHECK constraints: `max_seats > 0`, `0 ≤ available_seats ≤ max_seats`, `fee ≥ 0`, `end_date ≥ start_date`, `duration_weeks > 0`. |
| DB-06 | `reservations.active_key` shall be UNIQUE and contain `student_id:course_id` only while the reservation is active, so the database itself makes duplicate active reservations impossible while keeping history. |
| DB-07 | Seat decrement shall use the atomic conditional statement `UPDATE … SET available_seats = available_seats − 1 WHERE course_id = ? AND available_seats > 0` inside the reservation transaction (InnoDB row lock). |
| DB-08 | The complete creation script (`database/schema.sql`) and sample data (`database/sample_data.sql`) shall be provided. |

The schema, ER diagram and data dictionary are given in Part B §12–14.

## 6. Use Case Descriptions

![Figure 5: Use Case Diagram](../diagrams/svg/05_use_case_diagram.svg)

*Figure 5: UML use case diagram.*

### UC-01 Register Account

| Field | Description |
|---|---|
| Actor | Visitor |
| Precondition | The visitor is not logged in. |
| Main flow | 1. Visitor opens *Sign up*. 2. Enters name, e-mail, mobile, password and confirmation. 3. Client-side validation runs and the password strength meter updates. 4. Visitor submits. 5. System validates (FR-STU-02/03), hashes the password, stores the student and starts a session. 6. System redirects to the dashboard with a welcome message. |
| Alternate flow | 4a. Invalid data → errors shown next to the fields (client) or as notifications (server, HTTP 422); no record is created. 5a. E-mail already exists → "An account with this email already exists." |
| Postcondition | Student account exists; the student is logged in. |
| Requirements | FR-STU-01, 02, 03 |

### UC-02 Login / Logout

| Field | Description |
|---|---|
| Actor | Student, Administrator |
| Precondition | The account exists (and is active). |
| Main flow | 1. User opens the login page (student `/login`, admin `/admin/login`). 2. Enters credentials. 3. System verifies the password hash, clears and regenerates the session, records `last_login` and redirects to the dashboard. 4. *Logout* (POST) clears the session. |
| Alternate flow | 3a. Wrong credentials → generic error, HTTP 401. 3b. Deactivated student → "account has been deactivated". |
| Requirements | FR-STU-04/05/06, FR-ADM-01 |

### UC-03 Browse, Search and Filter Courses

| Field | Description |
|---|---|
| Actor | Visitor, Student |
| Main flow | 1. User opens *Browse Courses*. 2. System lists courses (9 per page). 3. User types a keyword and/or selects category, level, duration or availability chips and a sort order. 4. System shows the matching courses and their count. |
| Alternate flow | 4a. No match → empty state with *Reset filters*. |
| Requirements | FR-CRS-01..04 |

### UC-04 View Course Details and Check Seat Availability

| Field | Description |
|---|---|
| Actor | Visitor, Student |
| Main flow | 1. User opens a course card. 2. System shows all course attributes, a seat meter and the reservation policy. 3. The browser calls `/api/courses/<id>/availability` every 15 s or on *Check seats* and updates the seat count. |
| Requirements | FR-CRS-05/06, FR-SYS-01 |

### UC-05 Reserve Course

| Field | Description |
|---|---|
| Actor | Student |
| Precondition | The student is logged in; the course exists. |
| Main flow | 1. Student clicks *Reserve my seat*. 2. System shows the confirmation dialog. 3. Student confirms; the browser POSTs with the CSRF token. 4. System checks the course is open and not ended (FR-RES-03). 5. System checks that no active reservation exists (FR-RES-04). 6. System atomically decrements the seat (FR-RES-05/06). 7. System creates a *Pending* reservation with a unique ID (FR-RES-07). 8. System refreshes the course status and commits. 9. System shows the booking confirmation (FR-RES-08). |
| Alternate flows | 1a. Not logged in → redirect to login, then back. 4a. Upcoming/ended → error, no change. 5a. Duplicate → "You already have an active reservation for this course." 6a. No seat (including losing a race) → "Sorry, this course is full." and rollback. |
| Postcondition | Seat count reduced by one; reservation recorded. |
| Includes | UC-04 Check Seat Availability, Receive Booking Confirmation |

### UC-06 Cancel Reservation

| Field | Description |
|---|---|
| Actor | Student |
| Precondition | The student owns an active reservation and today < course start date. |
| Main flow | 1. Student clicks *Cancel* on *My reservations* or the confirmation page. 2. Confirms in the dialog. 3. System sets the status to *Cancelled*, records `cancelled_at`, clears `active_key`, adds one seat back and refreshes the course status. 4. Success message shown. |
| Alternate flows | 3a. Course already started → "Reservations can only be cancelled before the course start date." 3b. Already cancelled/rejected → invalid-state error. 3c. Reservation of another student → "Reservation not found." |
| Requirements | FR-RES-09/10/11 |

### UC-07 View My Reservations and History

| Actor | Student |
|---|---|
| Main flow | Student opens *My reservations*; the system lists reservations with ID, course, schedule, fee, reserved date and status in three tabs (Active, Cancelled/Rejected, Full history). |
| Requirements | FR-RES-12, FR-STU-08 |

### UC-08 Manage Courses

| Field | Description |
|---|---|
| Actor | Administrator |
| Main flow | 1. Admin opens *Courses*. 2. Clicks *Add new course*, completes the form and saves → course created with available seats equal to capacity. 3. *Edit* → changes saved; available seats recalculated as capacity − active reservations. 4. *Delete* → confirmation → course removed. |
| Alternate flows | 2a/3a. Validation error → messages shown, HTTP 422. 3b. Capacity below booked seats → rejected. 4a. Course has active reservations → deletion refused. |
| Requirements | FR-ADM-04/05/06 |

### UC-09 Manage Reservations (Approve / Reject)

| Actor | Administrator |
|---|---|
| Main flow | Admin filters reservations (e.g. *Pending*) and clicks *Approve* (Pending → Confirmed) or *Reject* (confirmation dialog; Pending/Confirmed → Rejected, seat restored, remarks stored). |
| Alternate flow | The action is invalid for the current state → error notification. |
| Requirements | FR-ADM-08/09 |

### UC-10 View Students, Dashboard and Reports

| Actor | Administrator |
|---|---|
| Main flow | Admin views dashboard statistics, the student list (search, view details, activate/deactivate) and the reports page, and downloads the reservations CSV. |
| Requirements | FR-ADM-03/07/10 |

## 7. Assumptions and Dependencies

- Assumptions AS-01 to AS-10 listed in the Project Overview apply.
- MySQL 8.0 (InnoDB engine) is installed and reachable with the configured credentials.
- Python 3.10+ and the packages in `requirements.txt` are installed.
- Users have JavaScript enabled. If it is not, server-side validation and plain forms still work, but live seat refresh and dialogs are unavailable.
- The server clock is correct, because course status and the cancellation deadline depend on the current date.

---

# PART B: SOFTWARE DESIGN DOCUMENT (SDD)

## 8. System Architecture Diagram

Figure 1 (above) shows the layered architecture. Requests flow **Browser → Flask blueprint (route) → service → ORM model → MySQL**, and responses flow back as rendered HTML or JSON. Cross-cutting concerns (sessions, role checks, CSRF) are handled in `security.py` as `before_request` hooks and decorators. Configuration is loaded from `.env` through `config.py`.

## 9. High-Level Design (HLD)

| Layer | Component | Responsibility | Source |
|---|---|---|---|
| Presentation | Jinja2 templates | Render 12+ screens using shared macros (course card, badges, seat meter) | `frontend/templates/` |
| Presentation | `style.css`, `app.js` | Design system; toasts, confirmation modal, validation, password meter, live seat polling | `frontend/static/` |
| Controller | `main`, `auth`, `courses`, `student`, `admin`, `api` blueprints | Map URLs to actions, read form data, call services, choose the response | `backend/app/routes/` |
| Cross-cutting | `security.py` | Load the current user, `@student_required`, `@admin_required`, CSRF, safe redirects | `backend/app/security.py` |
| Business | `auth_service` | Registration, authentication, profile, password change | `services/auth_service.py` |
| Business | `course_service` | Search/filter, CRUD, status derivation, capacity rules | `services/course_service.py` |
| Business | `reservation_service` | Reserve (atomic), cancel, approve, reject, ID generation | `services/reservation_service.py` |
| Business | `report_service` | Dashboard and report aggregates | `services/report_service.py` |
| Business | `validators` | Pure input-validation functions | `services/validators.py` |
| Data | `models.py` | ORM entities, constraints, derived properties | `backend/app/models.py` |
| Data | MySQL | Persistent storage, constraints, row locking | `database/schema.sql` |

## 10. Module Decomposition

![Figure 15: Module Decomposition](../diagrams/svg/15_module_decomposition.svg)

*Figure 15: Module decomposition of EduReserve.*

| Module | Sub-functions | Requirements |
|---|---|---|
| 1. Student | Registration, login/logout, profile, dashboard, my reservations, history | FR-STU-01..08, FR-RES-12 |
| 2. Course | Catalogue, search, filters, sort, pagination, details, status | FR-CRS-01..07 |
| 3. Reservation | Reserve, duplicate/capacity checks, seat update, ID, confirmation, cancellation | FR-RES-01..11 |
| 4. Administrator | Admin login, dashboard, course CRUD, students, approve/reject, reports | FR-ADM-01..10 |
| 5. Common services | Validation, hashing, session/CSRF, error pages, JSON API, configuration | FR-SYS-01..04, NFR-SEC-* |

## 11. Low-Level Design (LLD)

### 11.1 Key Classes

See the class diagram (Figure 6). The entities are `Category`, `Course`, `Reservation`, `Student` and `Admin`. `Student` and `Admin` share `PasswordMixin` (`set_password`, `check_password`). The service classes are implemented as Python modules with functions.

![Figure 6: Class Diagram](../diagrams/svg/06_class_diagram.svg)

*Figure 6: UML class diagram.*

### 11.2 Algorithm: `reserve_course(student_id, course_id)`

```text
1  course ← SELECT course BY id;              if none → raise NotFoundError
2  if course.status = 'Upcoming'             → raise CourseNotReservableError
3  if course.end_date < today                → raise CourseNotReservableError
4  if EXISTS reservation WHERE active_key = 'sid:cid' → raise DuplicateReservationError
5  rows ← UPDATE courses SET available_seats = available_seats − 1
          WHERE course_id = cid AND available_seats > 0        -- atomic, row-locked
6  if rows = 0  → ROLLBACK; raise CourseFullError
7  INSERT reservation(code = RSV-date-random, status = 'Pending', active_key = 'sid:cid', amount = fee)
8  if UNIQUE(active_key) violated → ROLLBACK; raise DuplicateReservationError
9  course.status ← (available_seats = 0 ? 'Full' : 'Available')
10 COMMIT; return reservation
```

### 11.3 Algorithm: `cancel_reservation(reservation_id, student_id)`

```text
1  r ← SELECT reservation; if none OR r.student_id ≠ student_id → raise NotFoundError
2  if r.status ∉ {Pending, Confirmed}         → raise InvalidStateError
3  if r.course.start_date ≤ today             → raise InvalidStateError
4  r.status ← 'Cancelled'; r.active_key ← NULL; r.cancelled_at ← now
5  UPDATE courses SET available_seats = available_seats + 1
     WHERE course_id = r.course_id AND available_seats < max_seats
6  refresh course status; COMMIT
```

### 11.4 Algorithm: `update_course(course_id, data)`

```text
1  booked ← COUNT active reservations of course
2  validate(data) with rule  max_seats ≥ booked
3  ensure course_code unique (excluding this course)
4  copy fields; available_seats ← max_seats − booked; refresh status; COMMIT
```

### 11.5 Request Handling Sequence

The detailed sequence for "Reserve a seat" is in Figure 7, and the activity flow in Figure 8.

![Figure 7: Sequence Diagram](../diagrams/svg/07_sequence_reserve.svg)

*Figure 7: UML sequence diagram for reserving a seat.*

![Figure 8: Activity Diagram](../diagrams/svg/08_activity_reserve.svg)

*Figure 8: UML activity diagram for reservation and cancellation.*

## 12. Data Flow Diagrams

![Figure 2: Level 0 DFD](../diagrams/svg/02_dfd_level0_context.svg)

*Figure 2: Context-level (Level 0) DFD.*

![Figure 3: Level 1 DFD](../diagrams/svg/03_dfd_level1.svg)

*Figure 3: Level 1 DFD.*

![Figure 4: Level 2 DFD](../diagrams/svg/04_dfd_level2_reserve.svg)

*Figure 4: Level 2 DFD for process 3.0 "Reserve Seat".*

## 13. Entity Relationship Diagram and Database Schema

![Figure 9: ER Diagram](../diagrams/svg/09_er_diagram.svg)

*Figure 9: ER diagram (Chen notation).*

![Figure 10: Database Schema](../diagrams/svg/10_database_schema.svg)

*Figure 10: Physical database design.*

**Normalisation:**

- **1NF:** all attributes are atomic (no repeating groups such as a "courses" list inside a student row).
- **2NF:** every table has a single-column surrogate key, so there are no partial dependencies.
- **3NF:** there are no transitive dependencies. The category name is stored only in `categories`, and student details are stored only in `students`. `reservations.amount` deliberately records the fee *at booking time* (historical fact), so it is not a derived duplicate of `courses.fee`. `courses.available_seats` is a controlled, constraint-checked denormalisation kept for atomic locking and fast reads; its consistency is checked by query 4 in `database/useful_queries.sql`.

## 14. Data Dictionary

### Table: `categories`

| Column | Data type | Null | Key / Constraint | Description |
|---|---|---|---|---|
| category_id | INT AUTO_INCREMENT | No | PK | Category identifier |
| name | VARCHAR(60) | No | UNIQUE | Category name, e.g. "Data Science" |
| description | VARCHAR(255) | Yes | | Short description |

### Table: `students`

| Column | Data type | Null | Key / Constraint | Description |
|---|---|---|---|---|
| student_id | INT AUTO_INCREMENT | No | PK | Student identifier |
| full_name | VARCHAR(100) | No | | 3–100 letters |
| email | VARCHAR(120) | No | UNIQUE, index | Login ID, stored in lower case |
| phone | VARCHAR(15) | Yes | | 10-digit mobile |
| password_hash | VARCHAR(255) | No | | PBKDF2-SHA256 salted hash |
| is_active | BOOLEAN | No | DEFAULT TRUE | False = deactivated by admin |
| created_at | DATETIME | No | DEFAULT now | Registration time |
| last_login | DATETIME | Yes | | Last successful login |

### Table: `admins`

| Column | Data type | Null | Key / Constraint | Description |
|---|---|---|---|---|
| admin_id | INT AUTO_INCREMENT | No | PK | Administrator identifier |
| username | VARCHAR(50) | No | UNIQUE | Login name |
| full_name | VARCHAR(100) | No | | Display name |
| email | VARCHAR(120) | No | UNIQUE | Contact e-mail |
| password_hash | VARCHAR(255) | No | | Salted hash |
| created_at / last_login | DATETIME | No / Yes | | Audit timestamps |

### Table: `courses`

| Column | Data type | Null | Key / Constraint | Description |
|---|---|---|---|---|
| course_id | INT AUTO_INCREMENT | No | PK | Internal identifier |
| course_code | VARCHAR(20) | No | UNIQUE | Public course ID, e.g. `PY-101` |
| title | VARCHAR(150) | No | index | Course name |
| description | TEXT | No | | ≥ 20 characters |
| instructor_name | VARCHAR(100) | No | | Instructor |
| category_id | INT | No | FK → categories (RESTRICT), index | Category |
| duration_weeks | INT | No | CHECK > 0 | 1–52 weeks |
| fee | DECIMAL(10,2) | No | CHECK ≥ 0 | Course fee (₹) |
| level | ENUM('Beginner','Intermediate','Advanced') | No | index | Difficulty |
| max_seats | INT | No | CHECK > 0 | Capacity (1–500) |
| available_seats | INT | No | CHECK 0..max_seats | Seats left |
| start_date / end_date | DATE | No | CHECK end ≥ start | Schedule |
| status | ENUM('Available','Full','Upcoming') | No | index | Derived / admin-set status |
| created_at / updated_at | DATETIME | No | | Audit timestamps |

### Table: `reservations`

| Column | Data type | Null | Key / Constraint | Description |
|---|---|---|---|---|
| reservation_id | INT AUTO_INCREMENT | No | PK | Internal identifier |
| reservation_code | VARCHAR(24) | No | UNIQUE | Public reservation ID `RSV-YYYYMMDD-XXXXXX` |
| student_id | INT | No | FK → students (CASCADE), index | Who reserved |
| course_id | INT | No | FK → courses (CASCADE), index | Which course |
| status | ENUM('Pending','Confirmed','Cancelled','Rejected') | No | index | Life-cycle state (Figure 11) |
| active_key | VARCHAR(40) | Yes | UNIQUE | `sid:cid` while active, NULL otherwise |
| amount | DECIMAL(10,2) | No | | Fee at booking time |
| reserved_at / updated_at | DATETIME | No | | Timestamps |
| cancelled_at | DATETIME | Yes | | When cancelled or rejected |
| admin_remarks | VARCHAR(255) | Yes | | Reason for approval/rejection |

## 15. State Models

![Figure 11: Reservation State Machine](../diagrams/svg/11_state_reservation.svg)

*Figure 11: Reservation life-cycle.*

![Figure 12: Course State Machine](../diagrams/svg/12_state_course.svg)

*Figure 12: Course status transitions.*

## 16. Interface Design

**Design language:** clean SaaS style inspired by Coursera and Udemy. Primary colour royal blue `#2547D0`, accent amber `#F59E0B`, success green `#15803D`, danger red `#C81E1E`, neutral greys, 12 px card radius and soft shadows. Typeface: *Plus Jakarta Sans*, falling back to *Segoe UI* / system fonts (works offline).

| Principle | Implementation |
|---|---|
| Consistency | One stylesheet with design tokens (`:root` variables); shared macros for course cards, badges, stats and seat meters |
| Navigation | Sticky top navigation adapted to role (visitor / student / admin); admin sidebar; breadcrumbs on course pages |
| Feedback | Toast notifications (auto-dismiss), inline field errors, live seat meter, empty states |
| Error prevention | Confirmation modal for reserve, cancel, delete, reject and deactivate; disabled buttons for full/upcoming courses |
| Responsiveness | CSS grid with breakpoints at 1080 px and 760 px; mobile hamburger menu; tables scroll horizontally |
| Accessibility | Semantic HTML, labels for every input, focus outlines, `aria` attributes on dialogs and toasts, colour + text for status |

Representative screens (full set in Exercise 8):

![Course listing](../screenshots/02_course_listing.png)

*Figure 16: Course listing with search and filters.*

![Admin dashboard](../screenshots/22_admin_dashboard.png)

*Figure 17: Administrator dashboard.*

---

# PART C: TESTING-PHASE DOCUMENTS

## 17. Software Testing Strategy

Testing follows the **V-model**: each development phase has a matching test level.

| Development phase | Test level | Technique / tool | Location |
|---|---|---|---|
| Requirements (SRS) | System / acceptance testing | End-to-end browser scenarios (Playwright + Edge), manual demo | `tools/capture_screenshots.py`, Exercise 8 |
| High-level design | Integration testing | Flask test client through HTTP → DB | `tests/integration/` |
| Low-level design | Unit testing | Pytest on services and validators | `tests/unit/` |
| Code | White-box testing | Statement, branch, condition, path and loop coverage; coverage.py | `tests/whitebox/` |
| Specification | Black-box testing | EP, BVA, decision table, state transition, error guessing | `tests/blackbox/` |

Testing proceeds **bottom-up**: validators and services first, then routes and database integration, then complete user workflows.

## 18. Testing Objectives

1. Verify that every functional requirement (FR-*) is implemented correctly.
2. Verify the critical business rules: no overbooking, no duplicate reservations, correct seat restoration and the cancellation deadline.
3. Verify security requirements: hashing, access control, CSRF, injection and XSS resistance.
4. Verify concurrency safety for the last seat.
5. Reach ≥ 80% statement coverage of the back end (achieved 93%).
6. Find and fix defects before release v1.0.0.

## 19. Testing Scope

**In scope:** all modules (student, course, reservation, administrator, API), database constraints, validation, authentication/authorisation, concurrency of reservation, UI workflows and responsive layout (screenshots at 1366 px and 390 px).

**Out of scope:** load testing above 100 users, penetration testing by third parties, cross-browser testing beyond Edge/Chromium, and payment/e-mail (not implemented).

## 20. Testing Methodology

- **Automated unit and integration tests** with Pytest. Each test creates a fresh application and an in-memory database (isolation, repeatability).
- **Test design techniques** from Exercises 6 and 7 (positive/negative cases, EP, BVA, decision tables, state transitions, error guessing, coverage-based white-box tests).
- **Coverage measurement** with `pytest-cov` (statement + branch).
- **End-to-end automated scenario** driving the real running application in Microsoft Edge with 15 assertions and 35 screenshots.
- **Manual exploratory testing** of the UI during development.
- **Regression testing:** the full suite is re-run before every commit to `develop` and every release (SCM plan).

## 21. Testing Environment

| Item | Specification |
|---|---|
| Hardware | Laptop, x64 CPU, 8 GB RAM |
| OS | Windows 11 Home |
| Runtime | Python 3.11.9, Flask 3.1.3, SQLAlchemy 2.1, Werkzeug 3.1 |
| Database | SQLite in-memory (unit/integration), SQLite file with real concurrent connections (IT-18), MySQL 8.0 (application runtime) |
| Test tools | Pytest 9.2, pytest-cov 7.1, Playwright 1.64 with Microsoft Edge |
| Browser | Microsoft Edge (Chromium), viewports 1366×800 and 390×844 |

## 22. Entry and Exit Criteria

| | Criteria |
|---|---|
| **Entry** | SRS baselined; module code complete and compiling; test environment set up (`pip install -r requirements.txt`); test data fixtures ready; unit tests written for the module. |
| **Suspension** | A blocker defect prevents more than 30% of tests from running (e.g. the database cannot connect). |
| **Exit** | 100% of planned test cases executed; 100% of High-priority tests passed; no open Critical/High defects; statement coverage ≥ 80%; end-to-end scenario passes; test summary report approved. |

## 23. Test Execution Report Template

| Field | Value |
|---|---|
| Test cycle ID | TC-YYYY-NN |
| Build / version | e.g. v1.0.0 (Git tag) |
| Executed by / date | |
| Environment | |

| Test ID | Requirement | Description | Expected | Actual | Status (Pass/Fail/Blocked) | Defect ID | Remarks |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## 24. Defect Report Template

| Field | Description |
|---|---|
| Defect ID | DEF-NNN |
| Title | One-line summary |
| Module / Requirement | e.g. Reservation / FR-RES-06 |
| Build / Environment | |
| Severity | Critical / High / Medium / Low |
| Priority | P1 / P2 / P3 |
| Steps to reproduce | 1. … 2. … |
| Expected result | |
| Actual result | |
| Attachments | Screenshot / log |
| Reported by / date | |
| Assigned to | |
| Status | New → Assigned → Fixed → Retested → Closed (or Reopened) |
| Resolution | |

**Defects actually recorded during development (all closed):**

| Defect ID | Title | Severity | Found by | Resolution |
|---|---|---|---|---|
| DEF-001 | Administrator "Add course" submit in the E2E script clicked the navbar *Logout* button (ambiguous selector `form button[type=submit]`) | Low (test script) | E2E run | Selector scoped to `main form`; re-run 15/15 PASS |
| DEF-002 | Admin sidebar background ended at viewport height on long pages | Low (UI) | Screenshot review | Background extended on `.admin-shell`; verified visually |
| DEF-003 | Student list showed an inverted "active reservations" count (counted closed instead of active) | Medium | Code review | Added `Student.active_reservation_count`; template corrected |
| DEF-004 | Cancel form accepted an arbitrary `next` URL (open-redirect risk) | High (security) | Code review | Replaced with `safe_next_url()`; covered by BB-EG8 |

## 25. Test Summary Report

| Item | Result |
|---|---|
| Build tested | v1.0.0 |
| Test execution date | 03 Nov 2026 |
| Total automated test cases executed | **156** |
| Passed / Failed / Skipped | **156 / 0 / 0** |
| Unit tests | 39 passed |
| Integration + system tests | 26 passed (including IT-18 concurrency) |
| White-box tests | 29 passed |
| Black-box tests | 62 passed |
| End-to-end browser checks | 15 / 15 passed |
| Back-end statement + branch coverage | **93%** (services: reservation 93%, course 94%, validators 96%, report 100%) |
| Open defects | 0 (4 found and closed, see §24) |
| Exit criteria met? | **Yes**: the system is recommended for release v1.0.0 |

Raw evidence: `tests/reports/pytest_output.txt`, `tests/reports/junit.xml`, `tests/reports/coverage_html/index.html`, `screenshots/e2e_results.txt`.

## 26. Conclusion

The SRS defines 41 uniquely identified functional requirements and 20 non-functional requirements for EduReserve. The design documents translate them into a layered architecture, a 3NF database and a set of consistent UML/DFD/ER models. The testing documents define the strategy, environment, criteria and templates. The summary report records the results actually achieved: all 156 automated tests pass with 93% coverage.
