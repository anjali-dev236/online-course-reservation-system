# Exercise 3B: Risk Management Document

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To identify, analyse, prioritise and plan responses to the risks of the Online Course Reservation System project, and to prepare a Risk Register and a Probability–Impact Matrix.

---

## 1. Introduction to Risk Management

A **risk** is an uncertain event that, if it occurs, has a negative effect on a project's schedule, cost, quality or scope. **Risk management** is the systematic process of identifying, analysing and responding to risks across the project life-cycle. It includes maximising the probability and impact of positive events and minimising those of negative events.

For EduReserve the most serious risks are **technical integrity risks** (overbooking or double booking of seats), **security risks** (theft of student credentials), and **schedule risks** typical of a time-boxed academic project. Risk management follows Boehm's approach: *identify → analyse → prioritise → plan → monitor → control*.

```text
  Identify ──► Analyse ──► Prioritise ──► Plan responses ──► Monitor & control
     ▲                                                                │
     └────────────────────── re-assess every week ─────────────────────┘
```

## 2. Risk Identification

Risks were identified through brainstorming, a checklist of common software project risks, review of the SRS (especially concurrency and security requirements) and lessons from similar web projects. They are grouped into categories.

| Category | Examples relevant to EduReserve |
|---|---|
| Project / schedule | Underestimated effort, academic deadlines clashing with exams |
| Requirements | Ambiguous or changing requirements (approval workflow, cancellation rules) |
| Technical | Race conditions on the last seat, MySQL connectivity/configuration, dependency versions |
| Security | Weak password storage, SQL injection, XSS, CSRF, exposed secrets |
| Data | Data loss, inconsistent seat counts, corrupt sample data |
| People | Single developer unavailable, limited experience with a technology |
| Operational | Demo machine failure during the viva, no internet in the exam hall |
| Quality | Insufficient testing, UI not responsive |

## 3. Risk Analysis

Each risk is rated on two 1–5 scales:

| Score | Probability (P) | Impact (I) |
|---|---|---|
| 1 | Very low (< 10%) | Negligible: no visible effect |
| 2 | Low (10–30%) | Minor: small delay or cosmetic defect |
| 3 | Medium (30–50%) | Moderate: feature degraded, ≤ 1 week delay |
| 4 | High (50–70%) | Major: key feature fails, demo affected |
| 5 | Very high (> 70%) | Critical: project failure, data breach or data loss |

**Risk score (exposure) = P × I** (range 1–25). **Severity:** 1–5 **Low**, 6–11 **Medium**, 12–19 **High**, 20–25 **Critical**.

## 4. Risk Register

| Risk ID | Risk description | P | I | Score | Severity | Mitigation strategy | Contingency plan | Responsible |
|---|---|---|---|---|---|---|---|---|
| R-01 | **Race condition**: two students reserve the last seat simultaneously, causing overbooking | 4 | 5 | 20 | Critical | Atomic conditional `UPDATE … WHERE available_seats > 0` inside a transaction; InnoDB row lock; CHECK constraint `available_seats ≥ 0`; concurrency test IT-18 | Run consistency query (useful_queries #4); reject the extra reservation and notify the student; restore the seat count | Developer |
| R-02 | **Duplicate reservations** by the same student (double click, two tabs) | 4 | 4 | 16 | High | Service-level check + UNIQUE `active_key` constraint; POST-only, confirm dialog; test UT-27/WB-P6 | Admin rejects the duplicate from Reservation Management; seat restored automatically | Developer |
| R-03 | **Credential theft**: passwords stored or transmitted insecurely | 3 | 5 | 15 | High | PBKDF2-SHA256 salted hashing; HttpOnly/SameSite cookies; generic login errors; HTTPS in production | Force password reset for all users; rotate `SECRET_KEY`; inform users | Developer |
| R-04 | **SQL injection / XSS / CSRF** attacks | 3 | 5 | 15 | High | ORM parameterised queries; Jinja2 auto-escaping; CSRF tokens; validation; tests BB-EG1–3, IT-17 | Take the site offline; restore DB from backup; patch and release a hotfix | Developer |
| R-05 | **Schedule overrun**: scope too large for the semester timeline | 4 | 4 | 16 | High | Phased plan (8 phases); prioritised requirements (H/M/L); weekly progress review; timebox low-priority features | Drop L-priority features (sorting, CSV) and present the core workflow; request guide's approval | Student / project manager |
| R-06 | **MySQL installation or connection failure** on the demo / examiner machine | 3 | 4 | 12 | High | Documented setup in README; `.env.example`; `/api/health` check; `--init-db` command | Switch to the built-in SQLite demo mode (`DATABASE_URL=sqlite:///ocrs_demo.db`), with no code change | Developer |
| R-07 | **Requirement ambiguity** (approval workflow, cancellation deadline, course status meanings) | 3 | 3 | 9 | Medium | Explicit assumptions AS-01..AS-10 documented and reviewed with the guide; prototype screens shown early | Change request through CCB (Exercise 3A); adjust the service rule (single place) | Analyst |
| R-08 | **Inconsistent seat count** after admin edits capacity below bookings | 3 | 4 | 12 | High | Validation `max_seats ≥ booked`; available seats recomputed from active reservations; test IT-13 | Recompute available seats with the SQL consistency query and fix the data | Developer |
| R-09 | **Data loss** (disk failure, accidental `DROP`) | 2 | 5 | 10 | Medium | Daily `mysqldump`; Git remote for code; separate least-privilege DB user | Restore the latest dump; re-run `sample_data.sql` for the demo | Config. manager |
| R-10 | **Dependency / version incompatibility** (Flask, SQLAlchemy, Python upgrades) | 2 | 3 | 6 | Medium | Exact versions pinned in `requirements.txt`; isolated virtual environment | Recreate the venv from `requirements.txt`; roll back to the last working tag | Developer |
| R-11 | **Insufficient testing** lets defects reach the viva | 3 | 4 | 12 | High | 156 automated tests; coverage ≥ 80% (93% achieved); E2E script; regression before each commit | Freeze features; fix-only period; demo only verified flows | Tester |
| R-12 | **Demo machine / network failure** in the exam hall | 2 | 4 | 8 | Medium | Fully offline-capable app (no CDN needed); screenshots and PDF documentation as backup; copy on USB and GitHub | Present from a backup laptop or use screenshots and recorded test reports | Student |
| R-13 | **Developer unavailability** (illness, exams) — single-person team | 2 | 4 | 8 | Medium | Buffer week in the schedule; clear documentation and code comments; work committed daily | Re-plan the scope with the guide; use buffer time | Student |
| R-14 | **Poor usability / non-responsive UI** reduces evaluation score | 2 | 3 | 6 | Medium | Design system, usability heuristics, responsive breakpoints; mobile screenshots verified | UI polish iteration in the release branch | UI designer |
| R-15 | **Secrets committed to Git** (`.env`, DB password) | 2 | 4 | 8 | Medium | `.gitignore` for `.env`; `.env.example` only; PCA audit `git grep` | Rotate the exposed secret immediately; purge history with `git filter-repo` | Config. manager |

## 5. Risk Prioritisation

Risks are ranked by score. Risks with score ≥ 12 (High/Critical) receive active mitigation **before** implementation of the related module.

| Rank | Risk ID | Score | Severity |
|---|---|---|---|
| 1 | R-01 Race condition on last seat | 20 | Critical |
| 2 | R-02 Duplicate reservations | 16 | High |
| 2 | R-05 Schedule overrun | 16 | High |
| 4 | R-03 Credential theft | 15 | High |
| 4 | R-04 Injection / XSS / CSRF | 15 | High |
| 6 | R-06 MySQL connectivity at demo | 12 | High |
| 6 | R-08 Inconsistent seat count on edit | 12 | High |
| 6 | R-11 Insufficient testing | 12 | High |
| 9 | R-09 Data loss | 10 | Medium |
| 10 | R-07 Requirement ambiguity | 9 | Medium |
| 11 | R-12, R-13, R-15 | 8 | Medium |
| 14 | R-10, R-14 | 6 | Medium |

## 6. Probability–Impact Matrix

Cells show the risk IDs. Colour bands: **Critical** (20–25), **High** (12–19), **Medium** (6–11), **Low** (1–5).

| Probability ↓ / Impact → | 1 Negligible | 2 Minor | 3 Moderate | 4 Major | 5 Critical |
|---|---|---|---|---|---|
| **5 Very high** | Low (5) | Medium (10) | High (15) | Critical (20) | Critical (25) |
| **4 High** | Low (4) | Medium (8) | High (12) | **R-02, R-05** (16) | **R-01** (20) |
| **3 Medium** | Low (3) | Medium (6) | **R-07** (9) | **R-06, R-08, R-11** (12) | **R-03, R-04** (15) |
| **2 Low** | Low (2) | Low (4) | **R-10, R-14** (6) | **R-12, R-13, R-15** (8) | **R-09** (10) |
| **1 Very low** | Low (1) | Low (2) | Low (3) | Low (4) | Low (5) |

## 7. Explanation of Major Risks

**R-01: Race condition on the last seat (Critical).** In a naïve implementation the server reads `available_seats = 1`, both requests pass the check, and both write `0` with two reservations: the course is overbooked. This was treated as the most important technical risk. The mitigation moves the check *into the database*: a single conditional `UPDATE … WHERE available_seats > 0` that InnoDB executes under a row lock, so the second transaction sees 0 rows affected and fails cleanly. A CHECK constraint is a second safety net. The mitigation is **verified** by test IT-18, in which 10 threads compete for 1 seat: exactly 1 succeeds and 9 receive "course is full".

**R-02: Duplicate reservations (High).** Double-clicks, two browser tabs or replayed requests could create two active reservations for one student. Mitigation: an application-level check (friendly message) plus a database-level UNIQUE index on `active_key`, which cannot be bypassed even under concurrency (WB-P6 simulates that bypass and proves the constraint holds).

**R-03 / R-04: Security (High).** A reservation system stores names, e-mails and phone numbers. Mitigations follow the OWASP Top 10: salted password hashing, ORM parameterised SQL, auto-escaped templates, CSRF tokens, session regeneration on login, role decorators and safe redirects. Black-box error-guessing tests (BB-EG1–EG9) check these defences.

**R-05: Schedule overrun (High).** All eight exercises plus a complete application make a large scope. Mitigation: work in phases (requirements → database → backend → frontend → tests → diagrams → documentation → validation), give requirements priorities, and automate repetitive work (diagram generator, screenshot script).

**R-06: Database unavailable at demo (High).** Mitigation: a step-by-step MySQL setup in the README, a health endpoint, and an **SQLite fallback**. Because the application uses SQLAlchemy, switching databases needs only one environment variable.

## 8. Risk Mitigation Summary (RMMM)

| Strategy type | Applied to |
|---|---|
| **Avoidance** (remove the cause) | R-01 (atomic SQL instead of read-check-write), R-15 (never store secrets in code) |
| **Reduction / mitigation** (lower P or I) | R-02, R-03, R-04, R-08, R-10, R-11, R-14 |
| **Transfer** | R-09 partly transferred to the GitHub / cloud backup provider |
| **Acceptance with contingency** | R-12, R-13 (low probability; contingency plans ready) |

## 9. Risk Monitoring

| Risk | Indicator (trigger) monitored | Frequency | Status on 03 Nov 2026 |
|---|---|---|---|
| R-01, R-02 | IT-18 / UT-27 / WB-P6 failing; consistency query returns rows | Every test run | Closed: tests pass |
| R-03, R-04 | Security tests failing; dependency advisories | Every test run / monthly | Mitigated |
| R-05 | Planned vs. actual phase completion more than 3 days late | Weekly | Closed: all phases complete |
| R-06 | `/api/health` not "connected" on the demo machine | Before demo | Mitigated (SQLite fallback ready) |
| R-08 | IT-13 failing | Every test run | Closed |
| R-11 | Coverage < 80% or any failing test | Every commit | Closed: 93%, 156/156 |
| Others | Weekly review of the register | Weekly | Open / monitored |

The register is reviewed weekly. New risks are added with the next free ID, and closed risks remain in the register for audit.

## 10. Risk Contingency Planning

| Trigger event | Contingency action | Owner | Time to execute |
|---|---|---|---|
| Overbooking detected (consistency query returns a row) | Lock the course (set Upcoming), reject the latest extra reservation, recompute seats, investigate the logs | Admin + developer | < 30 min |
| Security breach suspected | Take the site offline, rotate `SECRET_KEY` and DB password, force password resets, restore a clean backup, patch via `hotfix/*` | Developer | < 4 h |
| MySQL unavailable during viva | Set `DATABASE_URL=sqlite:///ocrs_demo.db`, run `python backend/run.py --init-db`, continue the demo | Student | < 5 min |
| Laptop failure during viva | Clone from GitHub onto a lab PC, or present the PDF documentation and screenshots | Student | < 15 min |
| Deadline at risk | Freeze features, drop L-priority items, focus on the core workflow and documentation | Student + guide | Immediate |

## 11. Conclusion

Fifteen risks were identified and analysed for EduReserve, and one of them was rated Critical. The highest-exposure risks (concurrency, duplicates and security) were handled by design decisions built into the database and service layer. These decisions are verified by automated tests, so the risk response is demonstrable, not only planned. Weekly monitoring and contingency plans keep the remaining risks under control.
