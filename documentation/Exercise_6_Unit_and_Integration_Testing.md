# Exercise 6: Test Cases for Unit Testing and Integration Testing

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To design, implement and execute unit test cases and integration test cases for the Online Course Reservation System.

---

## 1. Introduction

Every test case below is **implemented as an automated Pytest test** and was **actually executed**. The *Actual Result* and *Status* columns come from the recorded run on 03 Nov 2026 (`tests/reports/pytest_output.txt`, `tests/reports/junit.xml`). Test function names contain the test-case ID, e.g. `test_ut27_duplicate_reservation_prevented`.

| Item | Value |
|---|---|
| Unit test file | `tests/unit/test_unit.py` |
| Integration test files | `tests/integration/test_integration.py`, `test_concurrency.py`, `test_system.py` |
| Fixtures | `tests/conftest.py`: a fresh app and in-memory database per test; factory helpers |
| Command | `python -m pytest tests/unit tests/integration -v` |
| Result | **39 unit test executions** (36 test cases; UT-13 is parameterised ×4) and **26 integration/system tests**: **all passed** |

## 2. Difference between Unit Testing and Integration Testing

| Basis | Unit testing | Integration testing |
|---|---|---|
| Definition | Tests the smallest testable part (a function or class) **in isolation** | Tests the **interfaces and interaction** between combined modules |
| Object under test | e.g. `validate_password()`, `reserve_course()` | e.g. browser form → route → service → database → rendered page |
| Goal | Verify internal logic and correctness of one unit | Detect interface defects: wrong data passing, session handling, transaction boundaries, DB constraints |
| Dependencies | Minimal; other parts are stubbed or simple fixtures | Real collaborating modules (Flask routing, sessions, CSRF, ORM, DB) |
| Performed by | Developer | Developer / tester |
| When | First, during coding | After unit testing, before system testing |
| Knowledge needed | White-box (code) | Mostly black-box with knowledge of interfaces |
| Defects found | Logic errors, wrong boundary handling, wrong calculations | Mismatched interfaces, wrong redirects, missing commits, broken data flow |
| Speed / cost to fix | Fast, cheap | Slower; defects harder to localise |
| Example in EduReserve | UT-12: a 7-character password is rejected | IT-08: POST `/courses/5/reserve` decrements seats **in the DB** and the confirmation page shows the code |
| Approaches | — | Big-bang, **bottom-up (used)**, top-down, sandwich |

## 3. Unit Test Cases

Positive cases (P) verify correct behaviour on valid input; negative cases (N) verify rejection of invalid input.

| Test Case ID | Module | Test Scenario | Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|
| UT-01 (P) | Student registration | Register with valid data | Aarav Sharma, aarav@example.com, 9876543210, `Secure@123` ×2 | Student created with an ID; exactly 1 row with that e-mail | Student created, 1 row found | Pass |
| UT-02 (N) | Student registration | Duplicate e-mail | Same e-mail registered twice | `ValidationError` "already exists" | ValidationError raised with message | Pass |
| UT-03 (N) | Student registration | Invalid e-mail format | `aarav.example.com` | `ValidationError` "valid email" | ValidationError raised | Pass |
| UT-04 (N) | Student registration | Password ≠ confirmation | `Secure@123` / `Different@123` | `ValidationError` "do not match" | ValidationError raised | Pass |
| UT-05 (P) | Student registration | Password stored hashed | `Secure@123` | Hash ≠ plain text, starts with `pbkdf2:sha256`; `check_password` True | Hash stored, verification True | Pass |
| UT-06 (P) | Student login | Valid credentials | student@test.com / `Student@123` | Student returned; `last_login` set | Student returned, last_login set | Pass |
| UT-07 (N) | Student login | Wrong password | student@test.com / `Wrong@123` | `AuthenticationError` "Invalid email or password" | Raised with generic message | Pass |
| UT-08 (N) | Student login | Unregistered e-mail | nobody@test.com | Same generic error (no user enumeration) | Raised with generic message | Pass |
| UT-09 (N) | Student login | Deactivated account | is_active = False | `AuthenticationError` "deactivated" | Raised | Pass |
| UT-10 (P) | Student login | E-mail case/space insensitive | `"  STUDENT@Test.com "` | Login succeeds | Login succeeded | Pass |
| UT-11 (P) | Password validation | Strong password | `Secure@123` | No errors (`[]`) | `[]` | Pass |
| UT-12 (N) | Password validation | Too short (7 chars) | `Ab@1xyz` | Error "at least 8" | Error returned | Pass |
| UT-13 (N) | Password validation | Missing a character class (4 sub-cases) | `secure@123`, `SECURE@123`, `Secure@abc`, `Secure1234` | Errors: uppercase / lowercase / digit / special | Each specific error returned | Pass ×4 |
| UT-14 (P) | Course creation | Valid course form | ML-320, 25 seats, valid dates | Course created; available = max = 25; status Available | As expected | Pass |
| UT-15 (N) | Course creation | End date before start | end = today + 1, start = today + 30 | `ValidationError` "End date cannot be before" | Raised | Pass |
| UT-16 (N) | Course creation | Duplicate course code | ML-320 twice | `ValidationError` "already in use" | Raised | Pass |
| UT-17 (N) | Course creation | Invalid capacity | max_seats = 0 | `ValidationError` "Maximum seats" | Raised | Pass |
| UT-18 (P) | Course searching | Search by name | q = `python` | Only PY-101 returned | [PY-101] | Pass |
| UT-19 (P) | Course searching | Search by category name | q = `design` | Only UX-140 returned | [UX-140] | Pass |
| UT-20 (P) | Course searching | Combined filters | level = Advanced, duration = long | Only DSA-301 (12 wks) returned | [DSA-301] | Pass |
| UT-21 (N) | Course searching | No match | q = `quantum` | Empty list | `[]` | Pass |
| UT-22 (P) | Course availability | Status when 0 seats | available = 0 | `Full` | Full | Pass |
| UT-23 (P) | Course availability | Upcoming preserved | status Upcoming, available 0 | `Upcoming` | Upcoming | Pass |
| UT-24 (P) | Course reservation | Reserve available course | 10-seat course | Status Pending; code `RSV-…`; seats 10 → 9 | As expected | Pass |
| UT-25 (N) | Course reservation | Reserve Upcoming course | status Upcoming | `CourseNotReservableError` | Raised | Pass |
| UT-26 (N) | Course reservation | Non-existent course | course_id 9999 | `NotFoundError` | Raised | Pass |
| UT-27 (N) | Duplicate reservation prevention | Same student reserves twice | same student + course | 2nd call → `DuplicateReservationError`; seats only −1 | Raised; seats = 9 | Pass |
| UT-28 (P) | Seat availability update | Last seat taken | 1-seat course | available 0; status Full | 0, Full | Pass |
| UT-29 (N) | Seat availability update | Reserve full course | available 0 | `CourseFullError`; no reservation row | Raised; 0 rows | Pass |
| UT-30 (P) | Reservation cancellation | Cancel restores seat | reserve then cancel (1-seat course) | Cancelled; active_key NULL; seats 1; status Available | As expected | Pass |
| UT-31 (N) | Reservation cancellation | Cancel twice | cancelled reservation | `InvalidStateError` | Raised | Pass |
| UT-32 (N) | Reservation cancellation | Cancel another student's reservation | other student_id | `NotFoundError` | Raised | Pass |
| UT-33 (P) | Reservation cancellation | Re-book after cancel | reserve → cancel → reserve | New reservation allowed; 2 rows in history | 2 rows | Pass |
| UT-34 (P) | Admin authentication | Valid admin login | admin / `Admin@123` | Admin returned | Admin returned | Pass |
| UT-35 (N) | Admin authentication | Wrong password | admin / `admin123` | `AuthenticationError` "Invalid administrator credentials" | Raised | Pass |
| UT-36 (N) | Admin authentication | Empty fields | "", "" | `AuthenticationError` "required" | Raised | Pass |

**Unit test summary:** 36 test cases (39 executions including parameters): 16 positive and 20 negative, **all passed**.

## 4. Integration Test Cases

Integration tests use the Flask **test client**. Each request passes through routing, the session/CSRF layer, services, the ORM and the database. Results are checked both in the HTTP response and **directly in the database**.

| Test Case ID | Integrated modules | Test scenario | Preconditions | Test steps | Expected result | Actual result | Status |
|---|---|---|---|---|---|---|---|
| IT-01 | Student registration ↔ Database ↔ Session | Successful registration persists and logs in | Empty students table | 1. POST `/register` with valid data 2. Follow redirect | 200, "Your account has been created"; row in `students` with hashed password; session role = student | As expected | Pass |
| IT-02 | Registration ↔ Validation ↔ Database | Invalid registration not stored | Empty table | POST `/register` with password `weak` | HTTP 422; message "at least 8 characters"; 0 rows | 422, message shown, 0 rows | Pass |
| IT-03 | Login module ↔ Authentication ↔ Session | Login/logout life-cycle | Student exists | 1. POST `/login` 2. GET `/dashboard` 3. POST `/logout` 4. GET `/dashboard` | 302 → /dashboard; dashboard 200; after logout dashboard → 302 | As expected | Pass |
| IT-04 | Authorisation ↔ Student pages | Protected pages need login | Not logged in | GET `/dashboard`, `/my-reservations`, `/profile` | Each 302 → `/login` | All redirected | Pass |
| IT-05 | Authentication ↔ Admin module | Student cannot open admin area | Logged in as student | GET `/admin/` | 302 → `/admin/login` | Redirected | Pass |
| IT-06 | Course module ↔ Database ↔ API | Listing and search reflect DB | 2 courses | 1. GET `/courses/?q=python` 2. GET `/api/courses?q=design` | Page shows only the Python course; API count 1 = UX-140 | As expected | Pass |
| IT-07 | Course API ↔ Database | Availability API matches DB | Course 20 seats / 7 free | GET `/api/courses/<id>/availability` | JSON available 7, max 20, reservable true | As expected | Pass |
| IT-08 | Reservation ↔ Seat availability ↔ Confirmation page | Reserve via HTTP | Student logged in; 5-seat course | POST `/courses/<id>/reserve`, follow redirect | Confirmation shows reservation code and "Seat reserved!"; DB seats 5 → 4 | As expected | Pass |
| IT-09 | Reservation ↔ Seat availability | Full course blocked | Course 2 seats / 0 free | POST reserve | Flash "this course is full"; 0 reservations | As expected | Pass |
| IT-10 | Reservation ↔ Duplicate check ↔ DB | Duplicate blocked end-to-end | Student already reserved | POST reserve twice | 2nd shows "already have an active reservation"; 1 row; seats 4 | As expected | Pass |
| IT-11 | Cancellation ↔ Seat restoration ↔ Course status | Cancel reopens a full course | 1-seat course reserved (Full) | POST `/reservations/<id>/cancel` | "cancelled" shown; seats 1; status Available | As expected | Pass |
| IT-12 | Admin module ↔ Course management ↔ Catalogue | Admin creates a course | Admin logged in | POST `/admin/courses/new`, then GET `/courses/` | "created successfully"; new course visible publicly | As expected | Pass |
| IT-13 | Admin course edit ↔ Reservations ↔ Seats | Capacity change recalculates seats | 10-seat course with 1 reservation | Admin POST edit with max_seats 15 | max 15, available 14; reservation kept | As expected | Pass |
| IT-14 | Admin delete ↔ Reservation integrity | Cannot delete a course with active reservations | Course A reserved, course B empty | POST delete A, POST delete B | A refused ("has active reservations"), still exists; B deleted | As expected | Pass |
| IT-15 | Admin reservation management ↔ Seats | Reject restores seat | 3-seat course, 1 reservation | Admin POST `/admin/reservations/<id>/reject` with remarks | Status Rejected; seats back to 3 | As expected | Pass |
| IT-16 | Reservation ↔ Student dashboard ↔ Admin approval | Dashboard reflects reservation and approval | Student and admin exist | 1. Student reserves 2. Dashboard 3. Admin approves 4. Student opens My Reservations | Dashboard shows course + Pending; later page shows Confirmed | As expected | Pass |
| IT-17 | Security (CSRF) ↔ Login form | Missing CSRF token rejected | CSRF enabled | POST `/login` without token | HTTP 400 | 400 | Pass |
| IT-18 | Reservation ↔ Database transactions (concurrency) | 10 students race for the last seat | Course 30 seats / 1 free; 10 students; SQLite file DB with separate connections (MySQL via `TEST_MYSQL_URL`) | 10 threads call `reserve_course` simultaneously (barrier) | Exactly 1 "reserved", 9 "full"; available 0; status Full; 1 row | 1 reserved, 9 full, 1 row | Pass |
| ST-01 | Seed module ↔ Database | Demo data consistent | Empty DB | `seed_database()` | 14 courses, 3 students; for every course, available = max − active; 1 Full course | As expected | Pass |
| ST-02 | All public routes | Public pages render | 1 course | GET `/`, `/courses/`, details, login, register, admin login, health; GET unknown URL | 200 for all; 404 for unknown | As expected | Pass |
| ST-03 | All student routes | Student pages render | Logged in, 1 reservation | GET dashboard, reservations (3 tabs), profile, confirmation | 200 for all | As expected | Pass |
| ST-04 | Profile ↔ Auth service ↔ DB | Update profile and change password | Logged in | Update name/phone; wrong current password; correct change; re-login with new password | Data saved; wrong password rejected; new password works | As expected | Pass |
| ST-05 | All admin routes | Admin pages render | Admin logged in | GET 11 admin URLs incl. filters | 200 for all | As expected | Pass |
| ST-06 | Reports ↔ DB ↔ CSV | CSV export | 1 reservation | GET `/admin/reports/reservations.csv` | `text/csv`; header + 1 data row | As expected | Pass |
| ST-07 | Admin student management ↔ Login | Deactivated student cannot log in | Student exists | Admin toggles account, student tries login | HTTP 401, "deactivated" | As expected | Pass |
| ST-08 | Admin course form ↔ Validation | Invalid course form | Admin logged in | POST bad code/title | HTTP 422; "Course code must look like" | As expected | Pass |

**Integration test summary:** 26 test cases (18 IT + 8 ST), **all passed**.

## 5. Requirement Traceability Matrix (extract)

| Requirement | Unit tests | Integration tests |
|---|---|---|
| FR-STU-01/02/03 Registration and validation | UT-01..05, UT-11..13 | IT-01, IT-02 |
| FR-STU-04/05/06 Login/logout | UT-06..10 | IT-03, IT-04, ST-07 |
| FR-STU-07 Profile | — | ST-04 |
| FR-CRS-02/03 Search and filter | UT-18..21 | IT-06 |
| FR-CRS-06 Live availability | — | IT-07 |
| FR-CRS-07 Status derivation | UT-22, UT-23, UT-28 | IT-11 |
| FR-RES-03 Not reservable | UT-25, UT-26 | — |
| FR-RES-04 Duplicate prevention | UT-27 | IT-10 |
| FR-RES-05/06 Capacity and atomic seat update | UT-24, UT-28, UT-29 | IT-08, IT-09, IT-18 |
| FR-RES-09/10/11 Cancellation | UT-30..33 | IT-11 |
| FR-ADM-01/02 Admin auth | UT-34..36 | IT-05 |
| FR-ADM-04/05/06 Course CRUD | UT-14..17 | IT-12, IT-13, IT-14, ST-08 |
| FR-ADM-09 Approve/reject | — | IT-15, IT-16 |
| FR-ADM-10 Reports | — | ST-06 |
| NFR-SEC-01 Hashing | UT-05 | IT-01 |
| NFR-SEC-04 CSRF | — | IT-17 |
| NFR-REL-03 Concurrency | — | IT-18 |

## 6. Sample Test Code

```python
# tests/unit/test_unit.py
def test_ut27_duplicate_reservation_prevented(app):
    student, course = make_student(), make_course(seats=10)
    reserve_course(student.student_id, course.course_id)
    with pytest.raises(DuplicateReservationError):
        reserve_course(student.student_id, course.course_id)
    assert db.session.get(Course, course.course_id).available_seats == 9  # only one seat taken
```

```python
# tests/integration/test_integration.py
def test_it11_cancellation_restores_seat_and_reopens_course(client):
    make_student()
    course = make_course(seats=1)
    login_student(client)
    client.post(f"/courses/{course.course_id}/reserve")
    assert _course(course.course_id).status == "Full"
    reservation = Reservation.query.one()
    response = client.post(f"/reservations/{reservation.reservation_id}/cancel", follow_redirects=True)
    assert b"cancelled" in response.data
    course = _course(course.course_id)
    assert course.available_seats == 1 and course.status == "Available"
```

## 7. Execution Evidence

Actual console output (saved in `tests/reports/ex6_unit_integration_run.txt`):

```text
> python -m pytest tests/unit tests/integration -q
collected 65 items

tests\unit\test_unit.py .......................................          [ 60%]
tests\integration\test_concurrency.py .                                  [ 61%]
tests\integration\test_integration.py .................                  [ 87%]
tests\integration\test_system.py ........                                [100%]

======================= 65 passed in 179.60s (0:02:59) ========================
```

(The complete run of all 156 tests, with coverage, is in `tests/reports/pytest_output.txt`.)

## 8. Conclusion

36 unit test cases and 26 integration test cases, covering positive and negative scenarios, were designed for every module named in the exercise: registration, login, password validation, course creation, searching and availability, reservation, duplicate prevention, seat update, cancellation and admin authentication. Integration tests also covered registration ↔ DB, login ↔ authentication, course ↔ DB, reservation ↔ seats, cancellation ↔ restoration, admin ↔ course management and reservation ↔ dashboard. All tests were executed and passed. The concurrency test IT-18 additionally proves that the last seat cannot be double-booked.
