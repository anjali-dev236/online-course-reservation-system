# Exercise 3A: Software Configuration Management (SCM) Plan

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To prepare the Software Configuration Management plan for the Online Course Reservation System, covering identification, version control, change control, status accounting, audits, backup, release management and the Git/GitHub workflow.

---

## 1. Introduction

Software Configuration Management (SCM) is the discipline of **identifying, organising and controlling changes** to the artefacts produced during the software life-cycle (source code, database scripts, documents, diagrams, tests and configuration) so that the product's integrity and traceability are maintained at every point in time.

EduReserve is made up of several interdependent artefacts: Python back end, HTML/CSS/JS front end, MySQL scripts, Draw.io diagrams, test suites and eight practical documents. A change in one artefact, for example adding a column to `reservations`, requires matching changes in the ORM model, the SQL script, the ER diagram, the data dictionary and the tests. SCM keeps all of these synchronised.

## 2. Purpose of SCM

- To know **exactly which version** of each artefact makes up any release (e.g. v1.0.0 demonstrated in the viva).
- To control changes so that **only reviewed and tested changes** enter the main code line.
- To allow **reproduction** of any earlier version (rollback after a faulty change).
- To keep a complete **history** (who changed what, when and why).
- To support **parallel development** of features without breaking the working system.

## 3. SCM Objectives

| ID | Objective |
|---|---|
| SCM-O1 | Uniquely identify every configuration item (CI) and its version. |
| SCM-O2 | Keep all CIs under Git version control in one repository. |
| SCM-O3 | Process every change through a defined change-request and review procedure. |
| SCM-O4 | Record and report the status of every CI and change request. |
| SCM-O5 | Verify through audits that releases contain the correct and complete CIs. |
| SCM-O6 | Protect project assets with backups and a recovery procedure. |
| SCM-O7 | Produce repeatable, tagged releases. |

## 4. SCM Roles

| Role | Responsibility | Assigned to |
|---|---|---|
| Configuration Manager | Maintains the repository, branches, tags and CI register; runs audits | Student developer |
| Change Control Board (CCB) | Approves or rejects change requests | Student + project guide |
| Developer | Implements approved changes on feature branches | Student developer |
| Tester | Runs the test suite; verifies fixes | Student developer (tester role) |
| Reviewer | Reviews pull requests | Project guide / peer |

## 5. Configuration Identification

### 5.1 Naming Convention

```text
CI-<TYPE>-<NN>       TYPE ∈ { SRC (source), DB (database), DOC (document),
                              DGM (diagram), TST (test), CFG (configuration), REL (release) }
Version:  MAJOR.MINOR.PATCH   (Semantic Versioning)
          MAJOR - incompatible change (e.g. DB schema redesign)
          MINOR - new backward-compatible feature (e.g. CSV export)
          PATCH - bug fix (e.g. seat-count correction)
Git tags: v1.0.0, v1.0.1 …        Branches: feature/<name>, bugfix/<id>, release/<x.y>, hotfix/<name>
```

### 5.2 Baselines

| Baseline | Contents | Milestone |
|---|---|---|
| BL-1 Requirements baseline | CI-DOC-01, CI-DOC-02 (problem statement, SRS) | End of analysis |
| BL-2 Design baseline | CI-DGM-01..15, design part of CI-DOC-02, CI-DB-01 | End of design |
| BL-3 Code baseline | All CI-SRC, CI-DB, CI-CFG | Feature complete |
| BL-4 Release baseline (v1.0.0) | All CIs + test reports | Viva / submission |

## 6. Configuration Items

| CI ID | Item name | Description | Version | Owner | Status |
|---|---|---|---|---|---|
| CI-SRC-01 | `backend/app/__init__.py` | Application factory, blueprint registration, error handlers, CLI | 1.0.0 | Developer | Baselined |
| CI-SRC-02 | `backend/app/config.py` | Environment-based configuration classes | 1.0.0 | Developer | Baselined |
| CI-SRC-03 | `backend/app/models.py` | ORM models: Category, Student, Admin, Course, Reservation | 1.0.0 | Developer | Baselined |
| CI-SRC-04 | `backend/app/security.py` | Sessions, role decorators, CSRF, safe redirect | 1.0.0 | Developer | Baselined |
| CI-SRC-05 | `backend/app/services/auth_service.py` | Registration and authentication logic | 1.0.0 | Developer | Baselined |
| CI-SRC-06 | `backend/app/services/course_service.py` | Search, CRUD and status logic | 1.0.0 | Developer | Baselined |
| CI-SRC-07 | `backend/app/services/reservation_service.py` | Atomic reserve, cancel, approve, reject | 1.0.0 | Developer | Baselined |
| CI-SRC-08 | `backend/app/services/report_service.py` | Statistics and reports | 1.0.0 | Developer | Baselined |
| CI-SRC-09 | `backend/app/services/validators.py` | Input-validation rules | 1.0.0 | Developer | Baselined |
| CI-SRC-10 | `backend/app/routes/*.py` | Six blueprints (main, auth, courses, student, admin, api) | 1.0.0 | Developer | Baselined |
| CI-SRC-11 | `frontend/templates/**` | 21 Jinja2 templates | 1.0.0 | Developer / UI designer | Baselined |
| CI-SRC-12 | `frontend/static/css/style.css` | Design system stylesheet | 1.0.0 | UI designer | Baselined |
| CI-SRC-13 | `frontend/static/js/app.js` | Client behaviour (dialogs, validation, live seats) | 1.0.0 | Developer | Baselined |
| CI-DB-01 | `database/schema.sql` | MySQL DDL: tables, constraints, indexes, views, stored procedure | 1.0.0 | DB designer | Baselined |
| CI-DB-02 | `database/sample_data.sql` | Demo data | 1.0.0 | DB designer | Baselined |
| CI-DB-03 | `backend/app/seed.py` | Programmatic seed data | 1.0.0 | Developer | Baselined |
| CI-CFG-01 | `requirements.txt` | Pinned Python dependencies | 1.0.0 | Config. manager | Baselined |
| CI-CFG-02 | `.env.example` | Template of environment variables (no secrets) | 1.0.0 | Config. manager | Baselined |
| CI-CFG-03 | `.gitignore` | Excludes `.env`, `venv/`, caches, local DB | 1.0.0 | Config. manager | Baselined |
| CI-CFG-04 | `pytest.ini` | Test configuration and markers | 1.0.0 | Tester | Baselined |
| CI-TST-01 | `tests/unit/test_unit.py` | 39 unit tests | 1.0.0 | Tester | Baselined |
| CI-TST-02 | `tests/integration/*.py` | 26 integration/system tests incl. concurrency | 1.0.0 | Tester | Baselined |
| CI-TST-03 | `tests/whitebox/test_whitebox.py` | 29 white-box tests | 1.0.0 | Tester | Baselined |
| CI-TST-04 | `tests/blackbox/test_blackbox.py` | 62 black-box tests | 1.0.0 | Tester | Baselined |
| CI-TST-05 | `tools/capture_screenshots.py` | End-to-end scenario with 15 checks | 1.0.0 | Tester | Baselined |
| CI-DGM-01..15 | `diagrams/drawio/*.drawio` | 15 editable diagrams + generator | 1.0.0 | Designer | Baselined |
| CI-DOC-01 | Exercise 1 | Problem statement | 1.0 | Analyst | Approved |
| CI-DOC-02 | Exercise 2 | SRS, SDD and test documents | 1.0 | Analyst | Approved |
| CI-DOC-03 | Exercise 3A / 3B | SCM plan / risk management | 1.0 | Config. manager | Approved |
| CI-DOC-04..07 | Exercises 4–8 | CASE study, design, test cases, demonstration | 1.0 | Team | Approved |
| CI-DOC-08 | `README.md` | Installation and run guide | 1.0 | Developer | Approved |
| CI-REL-01 | Git tag `v1.0.0` | Release baseline BL-4 | 1.0.0 | Config. manager | Released |

## 7. Version Control Strategy

- **Tool:** Git (distributed VCS) with a private GitHub remote repository `online-course-reservation-system`.
- **Single repository** holds code, SQL, diagrams (text-based `.drawio` XML, so they can be diffed), tests and documents.
- **Commit rules:**
  - small, atomic commits, each with a clear message in *Conventional Commits* style: `feat(reservation): prevent duplicate active reservations`, `fix(admin): correct active count`, `docs(srs): add use cases`, `test(blackbox): add BVA for seats`;
  - every commit on `develop` and `main` must pass the full test suite;
  - secrets are never committed: `.env` is in `.gitignore`, and `.env.example` documents the variables.
- **Semantic version** numbers are recorded in Git tags and in the CI register.

## 8. Change Management Process

```text
 ┌────────────┐   ┌──────────────┐   ┌───────────┐   ┌───────────────┐   ┌──────────┐   ┌─────────┐
 │ 1. Change  │ → │ 2. Impact    │ → │ 3. CCB    │ → │ 4. Implement  │ → │ 5. Test & │ → │ 6. Merge │
 │  Request   │   │  analysis    │   │ decision  │   │ on branch     │   │  review   │   │ & record│
 └────────────┘   └──────────────┘   └───────────┘   └───────────────┘   └──────────┘   └─────────┘
                                         │ reject → close CR with reason
```

1. **Raise a change request (CR)** as a GitHub Issue using the template below.
2. **Impact analysis:** list the affected CIs (code, DB, diagrams, documents, tests), effort and risk.
3. **CCB decision:** approve, reject or defer.
4. **Implement** on a `feature/` or `bugfix/` branch.
5. **Verify:** all tests pass, new tests are added, and the pull request is reviewed.
6. **Merge** into `develop`, update the CI versions and status accounting, and close the CR.

**Change request template**

| Field | Example |
|---|---|
| CR ID | CR-007 |
| Title | Allow administrators to export reservations as CSV |
| Requested by / date | Institute admin, 20 Oct 2026 |
| Description / reason | Monthly reporting to management |
| Affected CIs | CI-SRC-10 (admin routes), CI-SRC-11 (reservations template), CI-DOC-02 (FR-ADM-10), CI-TST-02 |
| Priority / effort | Medium / 3 h |
| CCB decision | Approved, 21 Oct 2026 |
| Implemented in | branch `feature/csv-export`, PR #12, release v1.0.0 |

## 9. Configuration Status Accounting

Status accounting records the state of each CI and CR so that anyone can answer "what changed, and where is it now?".

| CR ID | Description | CIs affected | Status | Branch / PR | Release |
|---|---|---|---|---|---|
| CR-001 | Initial project skeleton and configuration | CI-SRC-01/02, CI-CFG-* | Closed | `feature/setup` | v0.1.0 |
| CR-002 | Database model and SQL schema | CI-SRC-03, CI-DB-01/02 | Closed | `feature/database` | v0.2.0 |
| CR-003 | Student registration and login | CI-SRC-04/05, templates | Closed | `feature/auth` | v0.3.0 |
| CR-004 | Course catalogue, search and filters | CI-SRC-06, templates | Closed | `feature/catalogue` | v0.4.0 |
| CR-005 | Transaction-safe reservation and cancellation | CI-SRC-07, CI-TST-02 | Closed | `feature/reservation-module` | v0.5.0 |
| CR-006 | Admin dashboard and course management | CI-SRC-08/10 | Closed | `feature/admin-dashboard` | v0.6.0 |
| CR-007 | CSV export of reservations | CI-SRC-10 | Closed | `feature/csv-export` | v1.0.0 |
| CR-008 | Fix open redirect in cancel form (DEF-004) | CI-SRC-10 | Closed | `bugfix/def-004` | v1.0.0 |
| CR-009 | Fix inverted active count on student list (DEF-003) | CI-SRC-03/11 | Closed | `bugfix/def-003` | v1.0.0 |

Useful Git commands for status accounting:

```bash
git log --oneline --graph --decorate --all      # history of all branches
git tag -n                                     # releases with notes
git diff v0.6.0 v1.0.0 --stat                  # what changed between releases
git log --follow backend/app/services/reservation_service.py   # history of one CI
```

## 10. Configuration Audits

| Audit | When | Checklist |
|---|---|---|
| **Functional Configuration Audit (FCA)** | Before each release | Every FR in the SRS has an implementation and at least one passing test (traceability matrix in Exercise 6); the full test suite passes; the E2E scenario passes. |
| **Physical Configuration Audit (PCA)** | Before each release | The release tag contains every CI listed in §6 at the stated version; `requirements.txt` installs cleanly into a fresh venv; `schema.sql` runs on a fresh MySQL; README instructions work; no secrets in the repository (`git grep -i password`). |
| **In-process audit** | Every pull request | Branch naming; commit messages; review approval; tests green. |

**FCA/PCA result for v1.0.0 (03 Nov 2026):** 156/156 tests passed, 93% coverage, 15/15 E2E checks passed, all CIs present, no secrets committed. **Audit passed.**

## 11. Backup and Recovery Strategy

| Asset | Backup method | Frequency | Retention | Recovery |
|---|---|---|---|---|
| Source code, docs, diagrams | Push to GitHub remote (off-site) + local clone | Every working session | Full history | `git clone` / `git checkout <tag>` |
| Release snapshot | Git tag + ZIP archive on cloud drive / USB | Each release | All releases | Extract archive |
| MySQL database | `mysqldump --single-transaction course_reservation_db > backup_YYYYMMDD.sql` | Daily (scheduled task) | 7 daily + 4 weekly | `mysql course_reservation_db < backup_YYYYMMDD.sql` |
| Configuration secrets (`.env`) | Stored separately in a password manager | On change | Current + previous | Recreate from `.env.example` + password manager |

**Recovery test:** a backup is restored into a scratch database once per month, and `useful_queries.sql` query 4 (seat consistency) is run on it.

## 12. Release Management

| Step | Activity |
|---|---|
| 1 | Create `release/x.y` from `develop` when the features for the release are complete. |
| 2 | Freeze features; only bug fixes go into the release branch. |
| 3 | Run the full regression suite, the E2E scenario and the FCA/PCA audits. |
| 4 | Update the version in the CI register and write the release notes (CHANGELOG). |
| 5 | Merge into `main`, tag `vX.Y.Z`, and merge back into `develop`. |
| 6 | Deploy: `pip install -r requirements.txt` → apply `schema.sql` (or migration) → `python backend/run.py`. |
| 7 | Post-release: monitor; urgent fixes go through `hotfix/*` → patch release. |

## 13. Git and GitHub Workflow

```bash
# one-time setup
git init
git remote add origin https://github.com/<user>/online-course-reservation-system.git
git checkout -b develop

# feature work
git checkout -b feature/reservation-module develop
# ... edit code, write tests ...
python -m pytest                    # must be green
git add backend/app/services/reservation_service.py tests/unit/test_unit.py
git commit -m "feat(reservation): atomic seat decrement and duplicate prevention"
git push -u origin feature/reservation-module
# open Pull Request feature/reservation-module → develop on GitHub, request review, merge

# release
git checkout -b release/1.0 develop
git checkout main && git merge --no-ff release/1.0
git tag -a v1.0.0 -m "EduReserve 1.0.0 - first complete release"
git push origin main --tags
git checkout develop && git merge --no-ff release/1.0
```

**GitHub features used:** Issues (change requests and defects), Pull Requests with review, branch protection on `main` and `develop` (no direct pushes; tests must pass), Releases (tag + notes), and optionally GitHub Actions to run `pytest` automatically on every push.

## 14. Branching Strategy

A simplified **Git Flow** model is used.

![Figure 14: Git branching strategy](../diagrams/svg/14_git_branching.svg)

*Figure 14: Git branching strategy.*

| Branch | Purpose | Created from | Merged into | Lifetime |
|---|---|---|---|---|
| `main` | Production-ready code; every commit is a tagged release | — | — | Permanent |
| `develop` | Integration of completed features | `main` | `release/*` | Permanent |
| `feature/*` | One feature or CR (e.g. `feature/reservation-module`) | `develop` | `develop` | Until merged |
| `bugfix/*` | Non-urgent defect fix | `develop` | `develop` | Until merged |
| `release/*` | Stabilise a release (e.g. `release/1.0`) | `develop` | `main` and `develop` | Until released |
| `hotfix/*` | Urgent fix to production (e.g. `hotfix/seat-count`) | `main` | `main` and `develop` | Until merged |

## 15. Sample Version History

| Version | Date | Type | Description | Author |
|---|---|---|---|---|
| 0.1.0 | 06 Oct 2026 | Minor | Project skeleton, Flask app factory, configuration, `.env.example` | Developer |
| 0.2.0 | 10 Oct 2026 | Minor | ORM models, MySQL schema, seed data | Developer |
| 0.3.0 | 13 Oct 2026 | Minor | Student registration, login/logout, password hashing, CSRF | Developer |
| 0.4.0 | 16 Oct 2026 | Minor | Course listing, search, filters, details page | Developer |
| 0.5.0 | 20 Oct 2026 | Minor | Atomic reservation, duplicate prevention, cancellation, confirmation | Developer |
| 0.6.0 | 24 Oct 2026 | Minor | Admin dashboard, course CRUD, student and reservation management | Developer |
| 0.7.0 | 28 Oct 2026 | Minor | Reports, CSV export, JSON API, live seat refresh | Developer |
| 0.9.0 | 31 Oct 2026 | Minor | Complete test suite (unit, integration, white/black box), diagrams | Tester / Designer |
| 1.0.0 | 03 Nov 2026 | Major | First complete release: defect fixes DEF-001..004, documentation, screenshots | Config. manager |
| 1.0.1 | (planned) | Patch | Hot-fix branch example: seat-count consistency check script | — |

*The dates above illustrate the planned SCM process for the practical file.*

## 16. Conclusion

The SCM plan identifies 30+ configuration items. It defines a Git-based version control and Git Flow branching strategy, a formal change-control procedure, status accounting, audits, backup/recovery and release management. Following this plan ensures that the EduReserve release demonstrated and submitted (v1.0.0) is complete, consistent, reproducible and traceable.
