# Exercise 7: Test Cases for White-Box and Black-Box Testing Techniques

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To design and execute test cases for the Online Course Reservation System using white-box techniques (statement, branch, condition, path coverage and loop testing) and black-box techniques (equivalence partitioning, boundary value analysis, decision tables, state-transition testing and error guessing).

---

## 1. Overview

| Approach | Basis for test design | Tester's knowledge | Implemented in | Test cases | Result |
|---|---|---|---|---|---|
| **White-box** (structural / glass-box) | Internal code structure: statements, branches, conditions, paths, loops | Source code required | `tests/whitebox/test_whitebox.py` | 29 | 29 passed |
| **Black-box** (functional / behavioural) | Specification (SRS): inputs, outputs, rules, states | No code knowledge required | `tests/blackbox/test_blackbox.py` | 62 | 62 passed |

All test cases below were executed with `python -m pytest tests/whitebox tests/blackbox -v`. The Actual/Status columns record the observed results.

---

# PART A: WHITE-BOX TESTING

## 2. Statement Coverage

**Meaning.** Statement coverage requires every executable statement of the unit to be executed at least once.

> Statement coverage = (statements executed ÷ total executable statements) × 100%

**Code under test:** `validate_full_name()`, `backend/app/services/validators.py` lines 54–62.

```python
54  def validate_full_name(name: str) -> list[str]:
55      name = (name or "").strip()                                   # S1
56      if not name:                                                  # S2
57          return ["Full name is required."]                         # S3
58      if len(name) < NAME_MIN or len(name) > NAME_MAX:              # S4
59          return [f"Full name must be between {NAME_MIN} and {NAME_MAX} characters."]   # S5
60      if not NAME_RE.match(name):                                   # S6
61          return ["Full name may contain only letters, spaces, dots, hyphens and apostrophes."]  # S7
62      return []                                                     # S8
```

Total executable statements = **8** (S1–S8).

| Test ID | Input | Execution path (statements) | Expected output | Actual | Status |
|---|---|---|---|---|---|
| WB-S1 | `""` | S1 → S2 → S3 | `["Full name is required."]` | Same | Pass |
| WB-S2 | `"Al"` | S1 → S2 → S4 → S5 | `["Full name must be between 3 and 100 characters."]` | Same | Pass |
| WB-S3 | `"R2D2 Robot"` | S1 → S2 → S4 → S6 → S7 | `["Full name may contain only letters…"]` | Same | Pass |
| WB-S4 | `"Priya Verma"` | S1 → S2 → S4 → S6 → S8 | `[]` (valid) | Same | Pass |

**Coverage calculation:**

| After test | Statements covered (cumulative) | Coverage |
|---|---|---|
| WB-S1 | S1, S2, S3 | 3/8 = 37.5% |
| + WB-S2 | + S4, S5 | 5/8 = 62.5% |
| + WB-S3 | + S6, S7 | 7/8 = 87.5% |
| + WB-S4 | + S8 | **8/8 = 100%** |

Because S3, S5, S7 and S8 are four mutually exclusive `return` statements, **at least 4 test cases** are needed for 100% statement coverage.

## 3. Branch (Decision) Coverage

**Meaning.** Branch coverage requires every decision to evaluate to both **True** and **False** at least once, so every edge of the control-flow graph is traversed.

> Branch coverage = (branch outcomes exercised ÷ total branch outcomes) × 100%

**Code under test:** `cancel_reservation()`, `backend/app/services/reservation_service.py` lines 122–132.

```python
122 def cancel_reservation(reservation_id, student_id, today=None):
124     today = today or date.today()
125     reservation = db.session.get(Reservation, reservation_id)
126     if reservation is None or reservation.student_id != student_id:      # D1
127         raise NotFoundError("Reservation not found.")
128     if not reservation.is_active:                                         # D2
129         raise InvalidStateError(f"A {reservation.status.lower()} reservation cannot be cancelled.")
130     if reservation.course.start_date <= today:                           # D3
131         raise InvalidStateError("Reservations can only be cancelled before the course start date.")
132     return _close_reservation(reservation, ReservationStatus.CANCELLED)
```

Decisions: D1, D2, D3, which give **6 branch outcomes** (D1-T, D1-F, D2-T, D2-F, D3-T, D3-F).

| Test ID | Input / setup | D1 | D2 | D3 | Execution path | Expected | Actual | Status |
|---|---|---|---|---|---|---|---|---|
| WB-B1 | reservation_id = 424242 (does not exist) | **T** | – | – | 125 → 126 → 127 | `NotFoundError` | Raised | Pass |
| WB-B2 | Reservation already Cancelled | F | **T** | – | 126 → 128 → 129 | `InvalidStateError` | Raised | Pass |
| WB-B3 | Active reservation, course starts **today** | F | F | **T** | 126 → 128 → 130 → 131 | `InvalidStateError` "before the course start date" | Raised | Pass |
| WB-B4 | Active reservation, course starts tomorrow | F | F | **F** | 126 → 128 → 130 → 132 | Status = Cancelled | Cancelled | Pass |

Branch outcomes covered: D1 {T: B1, F: B2–B4}, D2 {T: B2, F: B3–B4}, D3 {T: B3, F: B4} → **6/6 = 100% branch coverage** (which also implies 100% statement coverage of the function).

## 4. Condition Coverage

**Meaning.** Condition coverage requires every **atomic Boolean condition** inside a compound decision to take both True and False at least once. A stronger form, **MC/DC** (Modified Condition/Decision Coverage), additionally shows that each condition independently affects the outcome.

**Code under test:** `Course.is_reservable`, `backend/app/models.py` lines 184–190.

```python
184 @property
185 def is_reservable(self) -> bool:
186     return (
187         self.status == CourseStatus.AVAILABLE      # condition A
188         and self.available_seats > 0               # condition B
189         and not self.has_ended                     # condition C
190     )
```

Decision = **A ∧ B ∧ C** (Python short-circuits: B is evaluated only if A is True, and C only if A and B are True).

| Test ID | status | available_seats | end_date | A | B | C | Decision | Expected | Actual | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| WB-C1 | Available | 5 | today + 30 | T | T | T | **T** | True | True | Pass |
| WB-C2 | Upcoming | 5 | today + 30 | **F** | (not eval.) | (not eval.) | F | False | False | Pass |
| WB-C3 | Available | 0 | today + 30 | T | **F** | (not eval.) | F | False | False | Pass |
| WB-C4 | Available | 5 | today − 1 | T | T | **F** | F | False | False | Pass |

**Coverage:** A takes T (C1, C3, C4) and F (C2); B takes T (C1, C4) and F (C3); C takes T (C1) and F (C4) → **6/6 condition outcomes = 100% condition coverage**. The decision itself is True (C1) and False (C2–C4), so decision coverage is also 100%.

**MC/DC:** each pair differs in exactly one condition and flips the outcome: (C1, C2) for A, (C1, C3) for B, (C1, C4) for C. **MC/DC is achieved with n + 1 = 4 tests.**

Compound conditions also appear in D1 of `cancel_reservation` (`reservation is None or student_id ≠ owner`). Its second condition is exercised by unit test UT-32 (another student's reservation → `NotFoundError`).

## 5. Path Coverage (Basis Path Testing)

**Meaning.** Path coverage executes every independent path through the unit. With **McCabe's cyclomatic complexity** V(G), the number of linearly independent paths is calculated, and one test is designed for each.

**Code under test:** `reserve_course()`, `reservation_service.py` lines 47–95 (shown in Exercise 2 §11.2). Decision points:

| Node | Line | Decision |
|---|---|---|
| 2 | 56 | `course is None` |
| 3 | 58 | `course.status == UPCOMING` |
| 4 | 60 | `course.end_date < today` |
| 5 | 62 | `has_active_reservation(...)` |
| 7 | 72 | `result.rowcount == 0` |
| 9 | 85–87 | `flush()` raises `IntegrityError` |

![Figure 13: Control Flow Graph of reserve_course](../diagrams/svg/13_cfg_reserve_course.svg)

*Figure 13: Control flow graph of `reserve_course()`. Blue nodes are statements/decisions on the main path, red nodes are exception exits, and E is the exit node.*

**Cyclomatic complexity:**

- V(G) = P + 1 = 6 decision nodes + 1 = **7**
- V(G) = E − N + 2 = 22 edges − 17 nodes + 2 = **7**
- V(G) = number of regions = **7**

**Independent paths and test cases:**

| Test ID | Path | Input / setup | Expected | Actual | Status |
|---|---|---|---|---|---|
| WB-P1 | 1 → 2(T) → 2′ → E | course_id 777 (missing) | `NotFoundError` | Raised | Pass |
| WB-P2 | 1 → 2(F) → 3(T) → 3′ → E | Upcoming course | `CourseNotReservableError` "not opened" | Raised | Pass |
| WB-P3 | 1 → 2(F) → 3(F) → 4(T) → 4′ → E | Course ended 32 days ago | `CourseNotReservableError` "already ended" | Raised | Pass |
| WB-P4 | … 4(F) → 5(T) → 5′ → E | Student already holds an active reservation | `DuplicateReservationError` | Raised | Pass |
| WB-P5 | … 5(F) → 6 → 7(T) → 7′ → E | 0 available seats | `CourseFullError` | Raised | Pass |
| WB-P6 | … 7(F) → 8 → 9(T) → 9′ → E | Duplicate check bypassed (monkeypatched to simulate a race); UNIQUE `active_key` violated | `DuplicateReservationError`; seat decrement rolled back (still 4) | Raised; seats = 4 | Pass |
| WB-P7 | … 7(F) → 8 → 9(F) → 10 → E | Open course with 5 seats | Reservation Pending | Pending | Pass |

All **7/7 basis paths** are executed, so path coverage of the independent paths is 100%. Path WB-P6 is especially important: it proves that the **database constraint** still protects data integrity if the application-level check is ever bypassed by concurrency.

## 6. Loop Testing

**Meaning.** Loop testing checks the validity of loop constructs. For a **simple loop** with a maximum of *n* iterations, the classic test set is: skip the loop (0), 1 pass, 2 passes, *m* passes (m < n), n − 1, n, and n + 1 passes.

### 6.1 Simple loop: character scan in `validate_password()` (validators.py lines 25–42)

```python
34  if not any(c.isupper() for c in password):   # loop over every character
36  if not any(c.islower() for c in password):
38  if not any(c.isdigit() for c in password):
40  if not any(c in SPECIAL_CHARS for c in password):
```

The number of loop iterations equals the password length. The specification bound is n = 64 (`PASSWORD_MAX`). Inputs repeat the pattern `Aa1@`.

| Test ID | Loop iterations | Input (length) | Expected (length error?) | Actual | Status |
|---|---|---|---|---|---|
| WB-L1 | 0 (skip loop) | `""` (0) | Yes: "at least 8" | Yes | Pass |
| WB-L2 | 1 | `A` (1) | Yes | Yes | Pass |
| WB-L3 | 2 | `Aa` (2) | Yes | Yes | Pass |
| WB-L4 | m = 12 (typical) | `Aa1@Aa1@Aa1@` (12) | No | No | Pass |
| WB-L5 | n − 1 = 63 | 63 chars | No | No | Pass |
| WB-L6 | n = 64 | 64 chars | No | No | Pass |
| WB-L7 | n + 1 = 65 | 65 chars | Yes: "must not exceed 64" | Yes | Pass |

### 6.2 Simple loop over data: `category_report()` (report_service.py line 38)

```python
for category in Category.query.order_by(Category.name).all():   # loop over categories
    courses = category.courses
    max_seats = sum(c.max_seats for c in courses)                # nested loop over courses
    booked = sum(c.booked_seats for c in courses)
    rows.append({... "utilisation": round(booked * 100 / max_seats) if max_seats else 0})
```

| Test ID | Iterations | Setup | Expected | Actual | Status |
|---|---|---|---|---|---|
| WB-L8 | 0 | No categories | `[]` | `[]` | Pass |
| WB-L9 | 1 | 1 category with one course 10 seats / 4 free | `[{Programming, 1 course, 10, booked 6, 60%}]` | Same | Pass |
| WB-L10 | many (3; inner loop 0 and 1) | 3 categories; Programming 10/5 free, Design 20/20 free, Data Science empty | Programming 50%; Data Science 0 courses (inner loop skipped, no division by zero); Design booked 0 | Same | Pass |

### 6.3 Measured coverage

Coverage was measured with `pytest-cov` (statement + branch) over the full suite:

| Module | Statements | Branches | Coverage |
|---|---|---|---|
| `services/reservation_service.py` | 89 | 32 | 93% |
| `services/course_service.py` | 78 | 30 | 94% |
| `services/validators.py` | 128 | 58 | 96% |
| `services/report_service.py` | 27 | 2 | 100% |
| **Whole back end** | 1078 | 238 | **93%** |

The HTML report (`tests/reports/coverage_html/index.html`) highlights every executed and missed line.

---

# PART B: BLACK-BOX TESTING

## 7. Equivalence Partitioning (EP)

**Concept.** The input domain is divided into **equivalence classes** whose members the system should treat the same way. One representative value per class is enough, which reduces the number of tests while still covering every behaviour.

**Features tested:** student registration (e-mail and mobile fields) and course capacity (`max_seats`).

| Field | Valid classes | Invalid classes |
|---|---|---|
| E-mail | V1: `local@domain.tld` | I1: missing `@`; I2: missing top-level domain; I3: empty |
| Mobile (optional) | V2: 10 digits starting 6–9; V3: blank | I4: fewer than 10 digits; I5: non-numeric; I6: leading digit 0–5 |
| max_seats | V4: integer 1–500 | I7: < 1; I8: > 500; I9: non-numeric |

| Test ID | Class | Input | Expected output | Actual | Status |
|---|---|---|---|---|---|
| BB-EP1 | V1 | `student@example.com` | Valid | Valid | Pass |
| BB-EP2 | I1 | `student.example.com` | "Please enter a valid email address." | Rejected | Pass |
| BB-EP3 | I2 | `student@example` | Rejected | Rejected | Pass |
| BB-EP4 | I3 | `""` | "Email address is required." | Rejected | Pass |
| BB-EP5 | V2 | `9876543210` | Valid | Valid | Pass |
| BB-EP6 | V3 | `""` | Valid (optional) | Valid | Pass |
| BB-EP7 | I4 | `98765` | "must be a valid 10-digit mobile number" | Rejected | Pass |
| BB-EP8 | I5 | `98765abcde` | Rejected | Rejected | Pass |
| BB-EP9 | I6 | `1234567890` | Rejected | Rejected | Pass |
| BB-EP10 | V4 | `40` | Valid | Valid | Pass |
| BB-EP11 | I7 | `-5` | "Maximum seats must be between 1 and 500" | Rejected | Pass |
| BB-EP12 | I8 | `900` | Rejected | Rejected | Pass |
| BB-EP13 | I9 | `abc` | Rejected | Rejected | Pass |

## 8. Boundary Value Analysis (BVA)

**Concept.** Defects cluster at the **edges** of input ranges. For a range [min, max], test min − 1, min, min + 1, max − 1, max and max + 1.

**Features tested:** password length (registration/login), full-name length, seat capacity, available seats at reservation time, and the cancellation deadline.

| Test ID | Feature (range) | Input | Expected | Actual | Status |
|---|---|---|---|---|---|
| BB-BV1 | Password length [8, 64] | 7 chars | Invalid | Invalid | Pass |
| BB-BV2 | | 8 | Valid | Valid | Pass |
| BB-BV3 | | 9 | Valid | Valid | Pass |
| BB-BV4 | | 63 | Valid | Valid | Pass |
| BB-BV5 | | 64 | Valid | Valid | Pass |
| BB-BV6 | | 65 | Invalid | Invalid | Pass |
| BB-BV7 | Full name length [3, 100] | 2 | Invalid | Invalid | Pass |
| BB-BV8 | | 3 | Valid | Valid | Pass |
| BB-BV9 | | 4 | Valid | Valid | Pass |
| BB-BV10 | | 99 | Valid | Valid | Pass |
| BB-BV11 | | 100 | Valid | Valid | Pass |
| BB-BV12 | | 101 | Invalid | Invalid | Pass |
| BB-BV13 | Seat capacity [1, 500] | 0 | Invalid | Invalid | Pass |
| BB-BV14 | | 1 | Valid | Valid | Pass |
| BB-BV15 | | 2 | Valid | Valid | Pass |
| BB-BV16 | | 499 | Valid | Valid | Pass |
| BB-BV17 | | 500 | Valid | Valid | Pass |
| BB-BV18 | | 501 | Invalid | Invalid | Pass |
| BB-BV19 | Available seats at reservation (≥ 1 required) | 0 | Rejected (full); seats stay 0 | Rejected; 0 | Pass |
| BB-BV20 | | 1 (last seat) | Reserved; seats → 0 | Reserved; 0 | Pass |
| BB-BV21 | | 2 | Reserved; seats → 1 | Reserved; 1 | Pass |
| BB-BV22 | Cancellation deadline (today < start_date) | start = yesterday | Cancel rejected | Rejected | Pass |
| BB-BV23 | | start = today | Cancel rejected | Rejected | Pass |
| BB-BV24 | | start = tomorrow | Cancel allowed | Cancelled | Pass |

## 9. Decision Table Testing

**Concept.** Complex business rules that combine several conditions are written as a **decision table**: conditions × rules → actions. Each column (rule) becomes one test case.

**Feature tested:** *Reserve course* (POST `/courses/<id>/reserve`, tested through HTTP).

| Conditions / Actions | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| C1: Student logged in? | Y | N | Y | Y | Y |
| C2: Course open (not Upcoming)? | Y | – | N | Y | Y |
| C3: No active reservation for this course? | Y | – | – | N | Y |
| C4: Seat available? | Y | – | – | – | N |
| **A1:** Create reservation, seat −1, show confirmation | **X** | | | | |
| **A2:** Redirect to login | | **X** | | | |
| **A3:** Error "have not opened yet" | | | **X** | | |
| **A4:** Error "already have an active reservation" | | | | **X** | |
| **A5:** Error "this course is full" | | | | | **X** |

("–" = don't care: the rule is decided before this condition is evaluated.)

| Test ID | Rule | Setup | Expected | Actual | Status |
|---|---|---|---|---|---|
| BB-DT1 | R1 | Logged in, Available, no reservation, 5 seats | "Seat reserved!" confirmation | Shown | Pass |
| BB-DT2 | R2 | Not logged in | HTTP 302 → `/login` | 302 → /login | Pass |
| BB-DT3 | R3 | Logged in, course Upcoming | "have not opened yet" | Shown | Pass |
| BB-DT4 | R4 | Logged in, already reserved | "already have an active reservation" | Shown | Pass |
| BB-DT5 | R5 | Logged in, 0 seats | "this course is full" | Shown | Pass |

## 10. State Transition Testing

**Concept.** When behaviour depends on the current **state** and an **event**, tests are derived from the state diagram. They cover every valid transition and the important **invalid** ones (an event in a state that does not allow it).

**Feature tested:** reservation life-cycle (Figure 11) and course status (Figure 12).

![Figure 11: Reservation state machine](../diagrams/svg/11_state_reservation.svg)

**State transition table (reservation):**

| Current state ↓ / Event → | approve (admin) | cancel (student, before start) | reject (admin) |
|---|---|---|---|
| *(none)* — reserve | → **Pending** | – | – |
| **Pending** | → Confirmed | → Cancelled (seat +1) | → Rejected (seat +1) |
| **Confirmed** | ✗ invalid | → Cancelled (seat +1) | → Rejected (seat +1) |
| **Cancelled** (final) | ✗ invalid | ✗ invalid | ✗ invalid |
| **Rejected** (final) | ✗ invalid | ✗ invalid | ✗ invalid |

| Test ID | Start state | Event | Expected next state / result | Actual | Status |
|---|---|---|---|---|---|
| BB-ST1 | (none) | reserve_course | Pending | Pending | Pass |
| BB-ST2 | Pending | approve | Confirmed | Confirmed | Pass |
| BB-ST3 | Pending | cancel | Cancelled | Cancelled | Pass |
| BB-ST4 | Confirmed | cancel | Cancelled | Cancelled | Pass |
| BB-ST5 | Pending | reject | Rejected | Rejected | Pass |
| BB-ST6 | Confirmed | reject | Rejected | Rejected | Pass |
| BB-ST7 | Confirmed | approve | `InvalidStateError` (stays Confirmed) | Raised | Pass |
| BB-ST8 | Cancelled | approve / reject / cancel | `InvalidStateError` for all three | Raised ×3 | Pass |
| BB-ST9 | Rejected | cancel | `InvalidStateError` | Raised | Pass |
| BB-ST10 | Course: Available (1 seat) | reserve → cancel → reserve | Full → Available → Full | As expected | Pass |

Coverage: all 7 valid transitions and 5 invalid (state, event) pairs are exercised.

## 11. Error Guessing

**Concept.** Experienced testers **guess** inputs that commonly cause failures (empty values, special characters, injection strings, unauthorised access, wrong HTTP methods, invalid IDs) and test them explicitly.

| Test ID | Feature | Guessed error | Input / action | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| BB-EG1 | Course search | SQL injection | `q = ' OR '1'='1' --` | Treated as plain text: 0 results, no error, table intact | 0 results; table intact | Pass |
| BB-EG2 | Registration | Script tag in name | `<script>alert(1)</script>` | Name rejected | Rejected | Pass |
| BB-EG3 | Course search | Reflected XSS | `q = <script>alert(1)</script>` | Output HTML-escaped (`&lt;script&gt;`) | Escaped | Pass |
| BB-EG4 | Registration | Whitespace-only fields | name/e-mail/password = spaces | HTTP 422, no account | 422 | Pass |
| BB-EG5 | Reservation | Non-existent course ID | POST `/courses/999999/reserve` | "Course not found" | Shown | Pass |
| BB-EG6 | Course form | Negative fee | fee = −100 | Fee error | Rejected | Pass |
| BB-EG7 | Confirmation page | Viewing another student's booking (IDOR) | Student B opens A's confirmation URL | HTTP 404 | 404 | Pass |
| BB-EG8 | Login | Open redirect | `/login?next=https://evil.example.com` | Redirect to `/dashboard` only | /dashboard | Pass |
| BB-EG9 | Reservation | Reserve with GET (e.g. via link/prefetch) | GET `/courses/<id>/reserve` | HTTP 405; no reservation | 405; 0 rows | Pass |
| BB-EG10 | Course form | End date before start date | end = start − 1 | "End date…" error | Rejected | Pass |

## 12. White-Box vs Black-Box: Comparison

| Aspect | White-box testing | Black-box testing |
|---|---|---|
| Basis | Code structure | Requirements / specification |
| Knowledge of code | Required | Not required |
| Performed by | Developers | Testers, users |
| Techniques used here | Statement, branch, condition (MC/DC), basis path, loop | EP, BVA, decision table, state transition, error guessing |
| Finds | Unreachable code, missing branches, wrong logic, unhandled paths | Missing or incorrect functions, interface errors, rule violations, usability and security issues |
| Limitation | Cannot detect missing requirements | Cannot guarantee all code paths are executed |
| In EduReserve | 29 tests; 93% overall back-end coverage | 62 tests covering registration, login, reservation, seats and cancellation |

Using both approaches together (grey-box) gives confidence that the system does what the SRS requires *and* that every important line and path of the critical code has been executed.

## 13. Execution Summary

Actual console output (saved in `tests/reports/ex7_whitebox_blackbox_run.txt`):

```text
> python -m pytest tests/whitebox tests/blackbox -q --cov=backend/app/services --cov-branch --cov-report=term-missing
collected 91 items

tests\whitebox\test_whitebox.py .............................            [ 31%]
tests\blackbox\test_blackbox.py ........................................ [ 75%]
......................                                                   [100%]
======================= 91 passed in 123.36s (0:02:03) ========================
```

In this run (white-box and black-box tests only), the coverage report lists **no missed lines** inside `reserve_course` (lines 47–95), `cancel_reservation` (122–132), `validate_full_name` (54–62) or `category_report` (38–50). This confirms the 100% statement and branch coverage claimed above for these functions.

| Technique | Tests | Passed |
|---|---|---|
| Statement coverage | 4 | 4 |
| Branch coverage | 4 | 4 |
| Condition coverage | 4 | 4 |
| Path coverage | 7 | 7 |
| Loop testing | 10 | 10 |
| Equivalence partitioning | 13 | 13 |
| Boundary value analysis | 24 | 24 |
| Decision table | 5 | 5 |
| State transition | 10 | 10 |
| Error guessing | 10 | 10 |
| **Total** | **91** | **91** |

## 14. Conclusion

All ten techniques were applied to real features and real code of the Online Course Reservation System. White-box testing achieved 100% statement, branch, condition (including MC/DC) and basis-path coverage for the selected critical functions, and the loop tests confirmed correct behaviour at 0, 1, typical and boundary iteration counts. Black-box testing verified registration, login, reservation, seat capacity and cancellation against the SRS, including boundaries, rule combinations, state transitions and likely attacks. All 91 test cases passed.
