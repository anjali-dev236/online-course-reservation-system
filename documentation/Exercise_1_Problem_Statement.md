# Exercise 1: Development of Problem Statement

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To develop a complete and formal problem statement for the Online Course Reservation System, identifying the problem, the existing and proposed systems, objectives, scope, stakeholders, requirements and feasibility.

---

## 1. Project Title

**Online Course Reservation System (EduReserve)**: a web-based platform for discovering, reserving and managing seats in instructor-led courses.

## 2. Introduction

Training institutes, colleges and professional academies run many short-term and certificate courses every term, such as Python programming, data science, cloud computing, cyber security and design. Each course is taught by an instructor and has a **limited number of seats**. Students need to find a suitable course, know whether seats are still available and secure a place before the course fills. Administrators need to publish courses, control capacity, approve enrolments and monitor demand.

The **Online Course Reservation System** automates this whole process. Students register, browse and search the catalogue, see live seat availability, reserve a seat in one click, receive a unique reservation ID and cancel if their plans change. Administrators use a dashboard to manage courses, students and reservations and to generate reports. The system is built as a three-tier web application: an HTML/CSS/JavaScript front end, a Python Flask back end and a MySQL database.

## 3. Background of the Project

Most small and medium institutes still handle course enrolment through a mix of notice boards, spreadsheets, phone calls, messaging groups and paper forms at the front desk. A typical enrolment cycle looks like this:

1. The institute publishes a list of upcoming courses on a notice board, a PDF or a social media post.
2. Interested students call or visit the office to ask about dates, fees and remaining seats.
3. An office assistant writes the student's name in a register or adds a row to a shared spreadsheet.
4. When the course appears to be full, later enquiries are turned away. Cancellations are often not recorded, so seats stay "occupied" by students who are not coming.
5. At the end of the cycle, staff count rows manually to prepare enrolment reports.

This process is slow, error-prone and not transparent. As the number of courses and students grows, the institute cannot reliably answer the simplest question: **"How many seats are left in this course right now?"**

## 4. Existing System

The existing system is a **manual / semi-automated enrolment process** with these characteristics:

| Aspect | Existing practice |
|---|---|
| Course information | Printed notices, PDF brochures or social media posts that are not updated in real time |
| Seat availability | Known only to office staff and tracked in a register or spreadsheet |
| Registration | In person, by phone or through a generic online form without validation |
| Confirmation | Verbal confirmation or a hand-written receipt; no unique reservation number |
| Cancellation | Informal; often not recorded |
| Record keeping | Separate spreadsheets per course, maintained by different staff members |
| Reporting | Manual counting at the end of each term |

## 5. Limitations of the Existing System

1. **No real-time seat information.** Students cannot know whether a seat is available without contacting the office.
2. **Overbooking and double booking.** Two staff members updating the same spreadsheet can both give away the last seat. Nothing prevents the same student being entered twice.
3. **Lost or untracked cancellations.** Released seats are not returned to the pool, so courses look full when they are not.
4. **Limited accessibility.** Enrolment is possible only during office hours.
5. **No unique booking identity.** Without a reservation ID, disputes ("I had booked this seat!") cannot be resolved.
6. **Data redundancy and inconsistency.** The same student's details are typed again for every course, with spelling variations.
7. **Poor security and privacy.** Spreadsheets with personal data are shared freely, and no authentication or access control exists.
8. **Time-consuming reporting.** Management cannot see demand per category, seat utilisation or pending approvals without manual work.
9. **No audit trail.** Nobody can tell who changed a booking or when.

## 6. Proposed System

The proposed **Online Course Reservation System (EduReserve)** is a secure, database-driven web application that replaces the manual process with automated, rule-enforced workflows.

**Key features of the proposed system:**

- **Self-service student portal.** Students register, log in, browse, search and filter courses, view full course details and see **live seat availability**.
- **One-click reservation with business rules enforced by the system:**
  - a reservation is accepted only if a seat is free (*no overbooking*);
  - one active reservation per student per course (*no duplicates*);
  - seat count updated automatically on every reservation, cancellation or rejection;
  - **transaction-safe booking** so that two students can never both obtain the final seat.
- **Unique reservation ID** (for example `RSV-20261103-7F3A9C`) and a printable **booking confirmation**.
- **Cancellation** before the course start date, which restores the seat instantly.
- **Administrator dashboard** with statistics, course CRUD (add/edit/delete), student management, reservation approval or rejection, seat monitoring and downloadable reports.
- **Security:** salted password hashing, session-based authentication, role-based access control, CSRF protection and input validation on both client and server.
- **Single central MySQL database** in Third Normal Form, which removes redundancy and keeps the data consistent.

## 7. Objectives

| ID | Objective |
|---|---|
| OBJ-1 | Provide students with a 24×7 online catalogue of courses showing up-to-date seat availability. |
| OBJ-2 | Allow students to reserve, view and cancel course seats without visiting the institute. |
| OBJ-3 | Guarantee data integrity: no overbooking, no duplicate reservations and correct seat counts at all times, including under concurrent use. |
| OBJ-4 | Give every booking a unique, traceable reservation ID with timestamps and status history. |
| OBJ-5 | Give administrators a central dashboard to manage courses, students and reservations and to generate reports. |
| OBJ-6 | Protect user accounts and personal data with secure authentication and authorisation. |
| OBJ-7 | Deliver a modern, responsive and easy-to-use interface that works on desktops, tablets and mobile phones. |
| OBJ-8 | Follow a disciplined software engineering process covering requirements, design, configuration management, risk management and testing. |

## 8. Scope of the Project

**In scope**

- Student registration, login/logout, profile management and password change.
- Course catalogue with search (name, code, instructor, category) and filters (category, level, duration, availability), plus sorting and pagination.
- Course details: course ID, name, description, instructor, category, duration, fee, level, capacity, available seats, start and end dates, and status.
- Reservation: reserve, prevent duplicates, prevent overbooking, automatic seat update, unique reservation ID, timestamps and status, booking confirmation, cancellation with seat restoration, and reservation history.
- Administration: admin login, dashboard statistics, course add/edit/delete, student list and activation/deactivation, reservation approve/reject, seat monitoring, reports and CSV export.
- A JSON API for live seat availability and course search, used by the front end.

**Out of scope (future enhancements)**

- Online payment gateway and refunds.
- E-mail / SMS notifications.
- Waiting lists, course reviews and ratings.
- Multiple institutes (multi-tenancy) and instructor log-ins.
- Native mobile applications.

## 9. Stakeholders

| Stakeholder | Role / Interest |
|---|---|
| **Students** (primary users) | Discover courses, reserve and cancel seats, track bookings. |
| **Administrators** (primary users) | Maintain the catalogue, approve or reject reservations, monitor seats, prepare reports. |
| **Visitors** (secondary users) | Browse the public catalogue before registering. |
| **Instructors** | Benefit from accurate class sizes. They are represented in the course data but do not log in. |
| **Institute management** | Uses reports on demand, utilisation and revenue for planning. |
| **Development team** | Builds, tests and maintains the system: analyst, designer, developer, tester. |
| **Academic evaluator** | Assesses the project against the Software Engineering syllabus. |

## 10. Functional Requirements (summary)

The detailed, uniquely numbered requirements appear in the SRS (Exercise 2). In summary, the system shall:

1. **FR-1 Student management:** register a student with validated details; authenticate students; allow logout and profile/password updates.
2. **FR-2 Course browsing:** list all courses; search by name, code, instructor or category; filter by category, level, duration and availability; show full course details and live seat counts.
3. **FR-3 Reservation:** reserve a seat in an available course; block duplicate active reservations; block reservations when no seat is left or when the course is Upcoming or has ended; decrement seats atomically; generate a unique reservation ID; show a booking confirmation.
4. **FR-4 Cancellation:** let a student cancel an active reservation before the course start date and restore the seat.
5. **FR-5 Reservation history:** show each student their active and past reservations with status and timestamps.
6. **FR-6 Administration:** admin login; dashboard; add, edit and delete courses; view students; approve or reject reservations; monitor seat availability; generate reports.

## 11. Non-Functional Requirements (summary)

| Category | Requirement |
|---|---|
| Performance | Pages load in under 2 seconds on a typical broadband connection with 100 concurrent users; seat checks via the API respond in under 500 ms. |
| Reliability / Integrity | The available seat count is never negative and never exceeds capacity; no duplicate active reservations, even under concurrent requests. |
| Security | Passwords are stored only as salted PBKDF2-SHA256 hashes; role-based access; CSRF tokens on all state-changing forms; secrets kept in environment variables; protection against SQL injection and XSS. |
| Usability | Responsive UI from 360 px to desktop width; clear success and error notifications; confirmation dialogs for irreversible actions. |
| Maintainability | Layered architecture (routes → services → models), PEP 8 style, documented code, automated test suite. |
| Portability | Runs on Windows, Linux or macOS with Python 3.10+ and MySQL 8. |
| Availability | Designed for 99% availability during the enrolment period. |

## 12. Hardware Requirements

| Component | Minimum (development / demo) | Recommended (deployment) |
|---|---|---|
| Processor | Intel Core i3 / AMD Ryzen 3, 2 GHz | Quad-core 2.5 GHz or higher |
| RAM | 4 GB | 8 GB or more |
| Storage | 2 GB free disk space | 20 GB SSD |
| Network | Localhost (no internet needed for the demo) | Broadband / LAN |
| Client device | Any PC, laptop, tablet or smartphone with a modern browser | — |

## 13. Software Requirements

| Software | Purpose |
|---|---|
| Windows 10/11 (or Linux/macOS) | Operating system |
| Python 3.10 or later (3.11 used) | Back-end language runtime |
| Flask 3, Flask-SQLAlchemy 3, PyMySQL, python-dotenv, cryptography | Web framework, ORM, MySQL driver, configuration |
| MySQL Server 8.0 and MySQL Workbench | Relational database and administration tool |
| Google Chrome / Microsoft Edge / Firefox | Client browser |
| Visual Studio Code | IDE |
| Git and GitHub | Version control |
| Draw.io (diagrams.net) | CASE tool for UML, DFD and ER diagrams |
| Pytest, pytest-cov, Playwright | Automated testing and coverage |

## 14. Feasibility Study

### 14.1 Technical Feasibility

- The technologies (Python, Flask, MySQL, HTML/CSS/JS) are mature, well documented, open-source and widely taught.
- Flask-SQLAlchemy provides safe parameterised queries and transaction control. MySQL InnoDB provides row-level locking, which is required for race-free seat reservation.
- The development team has the required skills, and the system runs on an ordinary laptop.
- A working prototype was built and **156 automated tests pass** (Exercise 8), which demonstrates technical feasibility in practice.

**Conclusion: technically feasible.**

### 14.2 Economic Feasibility

| Item | Cost |
|---|---|
| Software licences (Python, Flask, MySQL Community, VS Code, Draw.io, Git) | ₹0 (all free / open-source) |
| Hardware | Existing laptop / lab PC (₹0 additional) |
| Development effort | Student project (~8–10 weeks) |
| Optional hosting (cloud VM or shared hosting) | ≈ ₹500–1,000 per month |

**Benefits:** less front-office workload, no revenue lost through untracked cancellations, better seat utilisation, 24×7 enrolment and faster reporting. Benefits outweigh the very low costs.

**Conclusion: economically feasible.**

### 14.3 Operational Feasibility

- Students are familiar with online shopping and booking websites, and the interface follows the same patterns (catalogue → details → reserve → confirmation).
- Administrators need minimal training: the dashboard uses familiar tables, buttons and forms, and every irreversible action asks for confirmation.
- The system fits the institute's existing workflow and simply digitises it.

**Conclusion: operationally feasible.**

## 15. Expected Outcomes

1. A fully functional, responsive web application for online course reservation.
2. Real-time, accurate seat availability, with overbooking and duplicate reservations eliminated.
3. A unique reservation ID and a printable confirmation for every booking.
4. A central, normalised MySQL database replacing scattered spreadsheets.
5. An administrator dashboard with live statistics and downloadable reports.
6. Secure handling of user credentials and personal data.
7. A complete set of software engineering artefacts covering problem statement, SRS, design diagrams, SCM plan, risk register, test plans and test reports, all traceable to the implemented system.

## 16. Conclusion

The problem statement shows that manual course enrolment cannot reliably manage limited seats, prevent double bookings or provide transparency. The proposed Online Course Reservation System addresses each of these limitations with an automated, secure and transaction-safe web application. The feasibility study confirms that the project is technically, economically and operationally viable. The following exercises specify, design, manage and test the system in detail.
