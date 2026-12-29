# Online Course Reservation System (EduReserve)

## Software Engineering Practical File

| | |
|---|---|
| **Project Title** | Online Course Reservation System |
| **Product Name** | EduReserve |
| **Subject** | Software Engineering (Practical) |
| **Student Name** | ______________________________ |
| **Roll / Enrolment No.** | ______________________________ |
| **Class / Semester** | ______________________________ |
| **Institution** | ______________________________ |
| **Submitted To** | ______________________________ |
| **Academic Year** | 2026 – 2027 |
| **Version** | 1.0.0 |

---

## 1. About this Practical File

This practical file documents the complete software engineering life-cycle of the **Online Course Reservation System**. It is a working web application in which students browse courses, check seat availability in real time, reserve seats and manage their bookings, while administrators manage the course catalogue, students and reservations.

Each of the eight prescribed exercises is a separate document. All of them describe **the same implemented system**. Requirement IDs, module names, table names, diagram numbers and test-case IDs stay the same in every document, so any item can be traced from the problem statement through the design and the code to the test results.

## 2. Index of Exercises

| No. | Exercise | Document |
|---|---|---|
| 1 | Development of Problem Statement | `Exercise_1_Problem_Statement` |
| 2 | Software Requirement Specification (SRS), Design Documents and Testing-Phase Documents | `Exercise_2_SRS_Design_and_Testing` |
| 3A | Software Configuration Management | `Exercise_3A_Software_Configuration_Management` |
| 3B | Risk Management | `Exercise_3B_Risk_Management` |
| 4 | Study and Usage of a Design-Phase CASE Tool (Draw.io) | `Exercise_4_CASE_Tool_Study_Drawio` |
| 5 | Performing the Design using a CASE Tool | `Exercise_5_Design_Using_CASE_Tool` |
| 6 | Test Cases for Unit Testing and Integration Testing | `Exercise_6_Unit_and_Integration_Testing` |
| 7 | Test Cases for White-Box and Black-Box Testing Techniques | `Exercise_7_White_Box_and_Black_Box_Testing` |
| 8 | Final Project Integration and Demonstration | `Exercise_8_Integration_and_Demonstration` |

## 3. Technology Stack (as implemented)

| Layer | Technology | Version used |
|---|---|---|
| Front end | HTML5, CSS3 (custom design system), vanilla JavaScript, Jinja2 templates | — |
| Back end | Python, Flask | Python 3.11, Flask 3.1 |
| ORM / DB connectivity | Flask-SQLAlchemy (SQLAlchemy 2.x), PyMySQL driver | 3.1 / 2.1 / 1.2 |
| Database | MySQL Server (InnoDB) | 8.0 |
| Testing | Pytest, pytest-cov, Playwright (end-to-end, Microsoft Edge) | 9.x / 7.x / 1.6x |
| CASE tool | Draw.io (diagrams.net) | Web / Desktop |
| IDE / VCS | Visual Studio Code, Git and GitHub | — |

## 4. Assumptions Made During Development

The brief left some points open. The following reasonable academic-project assumptions were made, and they are applied consistently in every document.

| ID | Assumption | Where it shows |
|---|---|---|
| AS-01 | A new reservation is created with status **Pending** and holds a seat immediately. The administrator then **approves** it (Pending → Confirmed) or **rejects** it (seat released). This satisfies both "receive booking confirmation" and "approve or manage reservations". | Reservation module, state diagram (Fig. 11) |
| AS-02 | A student may cancel a Pending or Confirmed reservation **only before the course start date**. | `cancel_reservation()`, BVA tests BB-BV22–24 |
| AS-03 | A course has one of three statuses: **Available**, **Full** or **Upcoming**. *Full* is set automatically when available seats reach 0. *Upcoming* is set by the administrator and means enrolment is not open yet. | `compute_status()`, Fig. 12 |
| AS-04 | A student may hold only **one active** (Pending/Confirmed) reservation per course, but may re-book after cancelling. History is kept, so cancelled rows are never deleted. | `active_key` UNIQUE column |
| AS-05 | Online payment is **out of scope**. The course fee is recorded on the reservation (`amount`) for reporting only. | Scope (Ex. 1 §8) |
| AS-06 | E-mail delivery of confirmations is out of scope. The confirmation is shown on screen and can be printed. | Confirmation page |
| AS-07 | Duration filter buckets: *Short* ≤ 4 weeks, *Medium* 5–8 weeks, *Long* ≥ 9 weeks. | `DURATION_BUCKETS` |
| AS-08 | Fees are shown in Indian Rupees (₹). A fee of 0 is displayed as "Free". | `currency` filter |
| AS-09 | Administrator accounts are created by the system owner (seed/SQL script). There is no public admin registration. | Security design |
| AS-10 | Automated tests run on an isolated in-memory SQLite database so they need no MySQL server. The production schema and the transaction logic are database-agnostic. A concurrency test can also be run against MySQL by setting `TEST_MYSQL_URL`. | `tests/conftest.py`, IT-18 |

## 5. Project Folder Structure

```text
online-course-reservation-system/
├── backend/                 Flask application (Python)
│   ├── app/
│   │   ├── __init__.py      application factory, error handlers
│   │   ├── config.py        configuration from environment variables
│   │   ├── models.py        SQLAlchemy ORM models (5 tables)
│   │   ├── security.py      sessions, role decorators, CSRF
│   │   ├── seed.py          demonstration data
│   │   ├── routes/          blueprints: main, auth, courses, student, admin, api
│   │   └── services/        business logic: auth, course, reservation, report, validators
│   └── run.py               entry point (run server / --init-db / --reset-db)
├── frontend/
│   ├── templates/           Jinja2 HTML pages (12+ screens)
│   └── static/              css/style.css, js/app.js
├── database/                schema.sql, sample_data.sql, useful_queries.sql
├── tests/                   unit, integration, whitebox, blackbox (156 automated tests)
├── diagrams/                drawio/ (editable), svg/ and png/ (rendered), src/ (generator)
├── documentation/           this practical file (Markdown, HTML and PDF)
├── screenshots/             35 screenshots captured by tools/capture_screenshots.py
├── tools/                   screenshot/E2E script, documentation builder
├── README.md
├── requirements.txt
└── .env.example
```
