# Exercise 5: Performing the Design using a CASE Tool (Draw.io)

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To design the Online Course Reservation System using the Draw.io CASE tool by preparing the architecture diagram, DFDs (Levels 0, 1, 2), UML use case, class, sequence and activity diagrams, the ER diagram and the database design diagram.

---

## 1. Design Artefacts Produced

Every diagram is provided as an **editable Draw.io file** in `diagrams/drawio/` (open with app.diagrams.net → *File → Open from → Device*, or the Draw.io desktop app / VS Code extension). SVG and PNG exports are in `diagrams/svg/` and `diagrams/png/`.

| Fig. | Diagram | Editable Draw.io file |
|---|---|---|
| 1 | System architecture diagram | `diagrams/drawio/01_system_architecture.drawio` |
| 2 | Context-level DFD (Level 0) | `diagrams/drawio/02_dfd_level0_context.drawio` |
| 3 | Level 1 DFD | `diagrams/drawio/03_dfd_level1.drawio` |
| 4 | Level 2 DFD (process 3.0 Reserve Seat) | `diagrams/drawio/04_dfd_level2_reserve.drawio` |
| 5 | UML use case diagram | `diagrams/drawio/05_use_case_diagram.drawio` |
| 6 | UML class diagram | `diagrams/drawio/06_class_diagram.drawio` |
| 7 | UML sequence diagram (reserve a seat) | `diagrams/drawio/07_sequence_reserve.drawio` |
| 8 | UML activity diagram (reserve and cancel) | `diagrams/drawio/08_activity_reserve.drawio` |
| 9 | ER diagram (Chen notation) | `diagrams/drawio/09_er_diagram.drawio` |
| 10 | Database design (physical schema) diagram | `diagrams/drawio/10_database_schema.drawio` |
| 11–12 | State machine diagrams (reservation, course) | `11_state_reservation.drawio`, `12_state_course.drawio` |
| 13 | Control flow graph of `reserve_course()` (used in Exercise 7) | `13_cfg_reserve_course.drawio` |
| 14 | Git branching strategy (used in Exercise 3A) | `14_git_branching.drawio` |
| 15 | Module decomposition | `15_module_decomposition.drawio` |

**Consistency rules applied across all diagrams.** The same names are used everywhere. The actors are *Student*, *Administrator* and *Visitor*. The data stores D1–D5 correspond to the tables `students`, `courses`, `reservations`, `admins` and `categories`, which correspond to the classes `Student`, `Course`, `Reservation`, `Admin` and `Category`. DFD process numbers match the module numbers (1.0 authentication … 7.0 reports), and the reservation statuses are always *Pending, Confirmed, Cancelled, Rejected*.

![Class diagram open in the Draw.io editor](../screenshots/drawio/drawio_editor_06_class_diagram.png)

*Figure 5.0: The class diagram opened for editing in the Draw.io editor, showing that the delivered files are genuine, editable Draw.io diagrams.*

---

## 2. System Architecture Diagram

![Figure 1: System Architecture](../diagrams/svg/01_system_architecture.svg)

*Figure 1: System architecture of the Online Course Reservation System.*

**Explanation.** The system follows a **layered three-tier architecture**:

- **Client tier:** the browser renders HTML5/CSS3 pages generated from Jinja2 templates. `app.js` adds client-side validation, confirmation dialogs and live seat checks via `fetch()` to the JSON API.
- **Web/controller tier:** six Flask **blueprints** receive HTTP requests: `main` (landing), `auth` (login/register), `courses` (browse/reserve), `student` (dashboard/cancel), `admin` (CRUD/approve) and `api` (JSON). The `security.py` layer applies session loading, role decorators and CSRF checks to every request.
- **Business-logic tier:** services contain all rules (validation, duplicate and capacity checks, status derivation, reports). Routes never access the database directly.
- **Data-access tier:** SQLAlchemy ORM models are mapped to MySQL through the PyMySQL driver with a connection pool.
- **Database:** MySQL 8 InnoDB provides transactions, constraints and row-level locks. Secrets come from `.env` through `config.py`.

This separation makes each layer testable on its own (unit tests target services; integration tests go through routes).

## 3. Context-Level DFD (Level 0)

![Figure 2: Level 0 DFD](../diagrams/svg/02_dfd_level0_context.svg)

*Figure 2: Context-level data flow diagram.*

**Explanation.** The whole system is one process, **0.0 Online Course Reservation System**, with two external entities.

| Flow | From → To | Data |
|---|---|---|
| F1 | Student → System | Registration details, login credentials, search/filter criteria, reservation and cancellation requests |
| F2 | System → Student | Course list and details, seat availability, booking confirmation (reservation ID), reservation history |
| F3 | Administrator → System | Admin credentials, course data (add/edit/delete), approve/reject decisions |
| F4 | System → Administrator | Dashboard statistics, student list, reservation list, seat monitor, reports (CSV) |

## 4. Level 1 DFD

![Figure 3: Level 1 DFD](../diagrams/svg/03_dfd_level1.svg)

*Figure 3: Level 1 data flow diagram.*

**Explanation.** Process 0.0 is decomposed into seven processes and five data stores.

| Process | Description | Reads | Writes |
|---|---|---|---|
| 1.0 Register & Authenticate | Creates student accounts; verifies student and admin credentials | D1 Students, D4 Admins | D1 Students |
| 2.0 Browse & Search Courses | Lists, searches and filters courses; shows details and seats | D2 Courses, D5 Categories | — |
| 3.0 Reserve Seat | Validates and records a reservation; decrements the seat | D2, D3 | D2 (seat −1), D3 (new Pending) |
| 4.0 Cancel Reservation | Cancels the student's reservation; restores the seat | D3 | D3 (Cancelled), D2 (seat +1) |
| 5.0 Manage Courses | Admin adds, edits and deletes courses | D5 | D2 |
| 6.0 Manage Reservations | Admin approves or rejects | D3 | D3 (status), D2 (seat +1 on reject) |
| 7.0 Generate Reports | Aggregates statistics | D1, D2, D3 | — |

**Balancing:** the inputs and outputs of the Level 1 diagram as a whole match the four flows of the context diagram (Student and Administrator flows only); no new external entity appears.

## 5. Level 2 DFD: Process 3.0 "Reserve Seat"

![Figure 4: Level 2 DFD](../diagrams/svg/04_dfd_level2_reserve.svg)

*Figure 4: Level 2 DFD decomposing process 3.0.*

**Explanation.** Process 3.0 is the most critical, so it is decomposed further. The sub-processes map line by line onto `reservation_service.reserve_course()`.

| Sub-process | Function | Code |
|---|---|---|
| 3.1 Verify Session & Course Status | Logged in? Course exists, not Upcoming, not ended? Errors go back to the student | `@student_required`, `if course is None`, `status == UPCOMING`, `end_date < today` |
| 3.2 Check Duplicate Reservation | Looks up `active_key = 'sid:cid'` in D3 | `has_active_reservation()` |
| 3.3 Lock & Decrement Seat | Atomic `UPDATE … WHERE available_seats > 0` on D2 (row lock) | `db.session.execute(update(Course)…)` |
| 3.4 Create Reservation Record | Inserts the Pending reservation with a unique code into D3 | `Reservation(...)`, `flush()` |
| 3.5 Update Course Status | Sets Full/Available in D2 and commits | `refresh_status(course)`, `commit()` |
| 3.6 Generate Confirmation | Returns the reservation ID and booking details to the student | `student.confirmation` view |

## 6. UML Use Case Diagram

![Figure 5: Use Case Diagram](../diagrams/svg/05_use_case_diagram.svg)

*Figure 5: UML use case diagram.*

**Explanation.**

- **Actors:** *Visitor* (unauthenticated), *Student* (inherits all Visitor use cases, shown by the generalisation arrow) and *Administrator*.
- **Visitor use cases:** Register Account, Browse Courses, View Course Details.
- **Student use cases:** Reserve Course, Cancel Reservation, View My Reservations & History, Manage Profile, Login, Logout.
- **Administrator use cases:** View Admin Dashboard, Monitor Seat Availability, Manage Courses (Add/Edit/Delete), View Registered Students, Manage Reservations (Approve/Reject), Generate Reports & Statistics, Login, Logout.
- **«include»:** *Reserve Course* always includes *Check Seat Availability* and *Receive Booking Confirmation*; *View Course Details* includes *Check Seat Availability*.
- **«extend»:** *Search & Filter Courses* optionally extends *Browse Courses*; *Cancel Reservation* extends *View My Reservations*; *Monitor Seat Availability* extends the *Admin Dashboard*.
- The note states that protected use cases include *Login*. Detailed descriptions (UC-01…UC-10) are in the SRS (Exercise 2 §6).

## 7. UML Class Diagram

![Figure 6: Class Diagram](../diagrams/svg/06_class_diagram.svg)

*Figure 6: UML class diagram.*

**Explanation.**

- **Entity classes** (`models.py`): `Category`, `Course`, `Reservation`, `Student` and `Admin`, with private attributes (−) and public operations (+). Derived operations such as `Course.booked_seats()`, `occupancy_percent()`, `has_ended()` and `is_reservable()` encapsulate the business meaning of the raw columns.
- **Abstract class** `PasswordMixin` («abstract», italic name) holds `password_hash`, `set_password()` and `check_password()`. **Generalisation** arrows from `Student` and `Admin` show that both inherit secure password handling (code reuse, a single point for the hashing policy).
- **Associations and multiplicities:**
  - `Category` ◇—— `Course`: **aggregation**, 1 to 0..*. A category groups courses, and courses can exist independently of how they are categorised. The database uses ON DELETE RESTRICT.
  - `Course` ◆—— `Reservation`: **composition**, 1 to 0..*. A reservation cannot exist without its course. The database uses ON DELETE CASCADE.
  - `Student` —— `Reservation`: association "makes", 1 to 0..*.
- **Enumerations** `CourseLevel`, `CourseStatus` and `ReservationStatus` give the allowed values of the typed attributes (mapped to MySQL ENUM columns).
- **Service classes** («service»): `AuthService`, `CourseService`, `ReservationService` and `ReportService` hold the operations of the business layer and have **«uses»** dependencies on the entities they manipulate.

## 8. UML Sequence Diagram: Reserve a Course Seat

![Figure 7: Sequence Diagram](../diagrams/svg/07_sequence_reserve.svg)

*Figure 7: UML sequence diagram for "Reserve a course seat".*

**Explanation.** The six lifelines are *Student*, *Browser UI*, the Flask route `courses.reserve()`, `ReservationService`, `CourseService` and the *MySQL Database*.

1. Messages 1–3: the student clicks *Reserve my seat*; the browser shows the confirmation dialog; the student confirms.
2. Message 4: the browser POSTs the form with the CSRF token. Message 5 is a self-call where the route runs `csrf_protect()` and `@student_required`.
3. Message 6: the route calls `reserve_course(student_id, course_id)`.
4. Messages 7–10: the service reads the course and checks for an active reservation with the same `active_key`.
5. The **alt** combined fragment shows the two outcomes of the atomic update:
   - **[available_seats > 0]:** the UPDATE affects 1 row (the row is locked), the reservation is inserted, `CourseService.refresh_status()` sets Available/Full, the transaction commits, and the route redirects the browser to the confirmation page showing the RSV-ID (messages 11–19).
   - **[else]:** the UPDATE affects 0 rows, the service raises `CourseFullError` and rolls back, and the route flashes "Course is full" (messages 20–22).

Dashed arrows with open heads are return messages, and solid arrows with filled heads are synchronous calls.

## 9. UML Activity Diagram: Reservation and Cancellation

![Figure 8: Activity Diagram](../diagrams/svg/08_activity_reserve.svg)

*Figure 8: UML activity diagram.*

**Explanation.** The flow starts at the initial node. The student browses courses and opens the details with live seat availability. A **decision** checks login (loop back through *Log in or register*). After the student confirms the reservation, three guarded decisions apply the business rules in order: *Course open & not ended?*, *Already holds an active reservation?* and *Seat available? (atomic UPDATE)*. Each failing guard leads to an error action (red) that flows to the final **merge**. On success the system decrements the seat, creates a Pending reservation with a unique ID, updates the course status and displays the confirmation. A last decision models the optional cancellation before the start date, which restores the seat (green action). All paths merge before the final node.

## 10. ER Diagram

![Figure 9: ER Diagram](../diagrams/svg/09_er_diagram.svg)

*Figure 9: Entity Relationship diagram (Chen notation).*

**Explanation.**

- **Entities (rectangles):** CATEGORY, COURSE, RESERVATION, STUDENT, ADMIN.
- **Attributes (ellipses):** all columns of each entity are shown. **Primary keys are underlined** (`category_id`, `course_id`, `reservation_id`, `student_id`, `admin_id`).
- **Relationships (diamonds) and cardinalities:**
  - CATEGORY **BELONGS TO** COURSE: **1 : N** (a category has many courses; each course belongs to exactly one category).
  - COURSE **HAS** RESERVATION: **1 : N**.
  - STUDENT **MAKES** RESERVATION: **1 : N**.
  - ADMIN **MANAGES** COURSE: **M : N**, a logical relationship (any administrator may manage any course). It is not stored as a table because no attribute of the relationship is needed.
- RESERVATION resolves the conceptual **M : N** relationship between STUDENT and COURSE ("a student reserves many courses; a course is reserved by many students") into two 1 : N relationships. It carries its own attributes (status, timestamps, amount).

## 11. Database Design Diagram

![Figure 10: Database Schema](../diagrams/svg/10_database_schema.svg)

*Figure 10: Physical database design (MySQL schema).*

**Explanation.** The ER model is mapped to five MySQL tables. PK columns are marked **PK** (underlined), foreign keys **FK** and unique columns **UQ**, and each column shows its MySQL data type. Arrows run from each foreign-key column to the referenced primary key with cardinalities **N → 1**:

- `courses.category_id` → `categories.category_id` (ON DELETE RESTRICT: a category in use cannot be deleted);
- `reservations.course_id` → `courses.course_id` and `reservations.student_id` → `students.student_id` (ON DELETE CASCADE).

The note lists the integrity rules that implement the business requirements directly in the database: the CHECK constraint on seats, the UNIQUE `active_key` for duplicate prevention, and the indexes for fast search. The DDL is in `database/schema.sql`.

## 12. Supporting Design Diagrams

![Figure 11: Reservation State Machine](../diagrams/svg/11_state_reservation.svg)

*Figure 11: Reservation state machine. Transitions are labelled `event [guard] / action`; Cancelled and Rejected are final states.*

![Figure 12: Course State Machine](../diagrams/svg/12_state_course.svg)

*Figure 12: Course status state machine. Full and Available alternate automatically with seat count; Upcoming is controlled by the administrator.*

![Figure 15: Module Decomposition](../diagrams/svg/15_module_decomposition.svg)

*Figure 15: Module decomposition. The five modules map onto the source files.*

## 13. Design Verification (Diagram ↔ Code Traceability)

| Design element | Implemented in | Verified by |
|---|---|---|
| Architecture layers (Fig. 1) | `routes/`, `services/`, `models.py` | All integration tests pass through these layers |
| DFD process 3.0 / Level 2 (Fig. 4) | `reservation_service.reserve_course()` | UT-24..29, WB-P1..P7 |
| DFD process 4.0 | `reservation_service.cancel_reservation()` | UT-30..33, WB-B1..B4 |
| Use case UC-05 Reserve (Fig. 5) | `courses.reserve` route | IT-08..10, BB-DT1..5, E2E |
| Class `Course.is_reservable()` (Fig. 6) | `models.py` | WB-C1..C4 |
| Sequence alt fragment (Fig. 7) | Atomic UPDATE + rowcount check | IT-18 (10 concurrent threads) |
| ER / schema constraints (Fig. 9–10) | `schema.sql`, `models.py` `__table_args__` | UT-27, WB-P6, IT-14 |
| State machine (Fig. 11) | status checks in services | BB-ST1..ST10 |

## 14. Conclusion

Using Draw.io, the complete design of the Online Course Reservation System was produced. It comprises the architecture, the three DFD levels, the use case, class, sequence, activity and state diagrams, the ER diagram and the physical database design, all in standard notation, consistently named and supplied as editable `.drawio` files. The traceability table shows that every diagram maps to implemented code and to passing tests.
