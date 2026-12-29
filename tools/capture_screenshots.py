"""
Exercise 8 - automated end-to-end demonstration + screenshots.

Drives the RUNNING application (python backend/run.py) with headless Microsoft
Edge, performs the main student and administrator workflows exactly as a user
would, and saves a screenshot of every important page into screenshots/.

    python backend/run.py --reset-db      # fresh demo data
    python backend/run.py                 # in another terminal
    python tools/capture_screenshots.py
"""
import sys
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:5000"
OUT = Path(__file__).resolve().parents[1] / "screenshots"
OUT.mkdir(exist_ok=True)
results = []


def shot(page, name, full=True):
    page.wait_for_timeout(250)
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=full)
    print("  saved", name)


def check(description, condition):
    results.append((description, bool(condition)))
    print(("  PASS " if condition else "  FAIL ") + description)


def confirm_modal(page, name=None):
    expect(page.locator("#confirm-modal")).to_have_class("modal-backdrop open")
    if name:
        shot(page, name, full=False)
    page.click("#confirm-modal [data-ok]")
    page.wait_for_load_state("networkidle")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        ctx = browser.new_context(viewport={"width": 1366, "height": 800}, device_scale_factor=1)
        page = ctx.new_page()

        print("Public pages")
        page.goto(BASE + "/")
        shot(page, "01_landing_page")
        page.goto(BASE + "/courses/")
        shot(page, "02_course_listing")
        page.fill("input[name=q]", "data")
        page.click("form.searchbar button")
        page.click("text=Beginner")
        check("Search 'data' + Beginner filter returns Introduction to Data Science",
              page.locator(".course-card", has_text="Introduction to Data Science").count() == 1)
        shot(page, "03_course_search_and_filter")

        print("Registration and validation")
        page.goto(BASE + "/register")
        page.fill("#full_name", "A1")
        page.fill("#email", "not-an-email")
        page.fill("#password", "abc")
        page.fill("#confirm_password", "xyz")
        page.click("main form button[type=submit]")
        check("Client-side validation blocks invalid registration", page.url.endswith("/register")
              and page.locator(".input.is-invalid").count() >= 3)
        shot(page, "04_registration_validation_errors")
        page.fill("#full_name", "Neha Gupta")
        page.fill("#email", "neha.gupta@example.com")
        page.fill("#phone", "9123456780")
        page.fill("#password", "Neha@2026")
        page.fill("#confirm_password", "Neha@2026")
        shot(page, "05_registration_form_filled")
        page.click("main form button[type=submit]")
        page.wait_for_load_state("networkidle")
        check("New student registered and redirected to dashboard", page.url.endswith("/dashboard"))
        shot(page, "06_new_student_dashboard")
        page.click("text=Logout")

        print("Login")
        page.goto(BASE + "/login")
        page.fill("#email", "aarav.sharma@example.com")
        page.fill("#password", "Wrong@123")
        page.click("main form button[type=submit]")
        check("Wrong password rejected", "Invalid email or password" in page.content())
        shot(page, "07_login_failed")
        page.fill("#email", "aarav.sharma@example.com")
        page.fill("#password", "Student@123")
        shot(page, "08_student_login")
        page.click("main form button[type=submit]")
        page.wait_for_load_state("networkidle")
        shot(page, "09_student_dashboard")

        print("Course reservation")
        page.goto(BASE + "/courses/3")  # DSA-301
        seats_before = int(page.locator("[data-seats]").first.inner_text())
        shot(page, "10_course_details")
        page.click("[data-reserve-btn]")
        confirm_modal(page, "11_reservation_confirm_dialog")
        check("Reservation redirects to confirmation page", "/confirmation" in page.url)
        shot(page, "12_booking_confirmation")
        code = page.locator(".ticket-code").inner_text()
        page.goto(BASE + "/courses/3")
        seats_after = int(page.locator("[data-seats]").first.inner_text())
        check(f"Seat count decreased by one ({seats_before} -> {seats_after})", seats_after == seats_before - 1)
        shot(page, "13_course_already_reserved")

        print("Duplicate and full-course prevention")
        page.goto(BASE + "/courses/7")  # REACT-210 (full)
        check("Full course shows disabled 'Course full' button", page.locator("button:has-text('Course full')").is_disabled())
        shot(page, "14_full_course")
        page.goto(BASE + "/courses/9")  # DEVOPS-310 (upcoming)
        shot(page, "15_upcoming_course")
        # A direct POST attempt for a duplicate is covered by tests; here we show the guard in the UI
        page.goto(BASE + "/my-reservations")
        check("New reservation listed in My Reservations", code in page.content())
        shot(page, "16_my_reservations")

        print("Cancellation")
        row = page.locator("tr", has_text=code)
        row.locator("button:has-text('Cancel')").click()
        confirm_modal(page, "17_cancel_confirm_dialog")
        check("Cancellation success message shown", "cancelled" in page.content())
        shot(page, "18_after_cancellation")
        page.goto(BASE + "/courses/3")
        check("Seat restored after cancellation", int(page.locator("[data-seats]").first.inner_text()) == seats_before)
        page.goto(BASE + "/my-reservations?tab=history")
        shot(page, "19_reservation_history")
        page.goto(BASE + "/profile")
        shot(page, "20_student_profile")
        page.click("text=Logout")

        print("Administrator")
        page.goto(BASE + "/admin/login")
        page.fill("#username", "admin")
        page.fill("#password", "Admin@123")
        shot(page, "21_admin_login")
        page.click("main form button[type=submit]")
        page.wait_for_load_state("networkidle")
        shot(page, "22_admin_dashboard")
        page.goto(BASE + "/admin/courses")
        shot(page, "23_course_management")

        page.goto(BASE + "/admin/courses/new")
        start = date.today() + timedelta(days=40)
        page.fill("#course_code", "CYB-210")
        page.select_option("#category_id", label="Cyber Security")
        page.fill("#title", "Network Security Essentials")
        page.fill("#description", "Firewalls, VPNs, intrusion detection and secure network design with hands-on labs.")
        page.fill("#instructor_name", "Dr. Farhan Ali")
        page.select_option("#level", "Intermediate")
        page.fill("#duration_weeks", "6")
        page.fill("#fee", "3299")
        page.fill("#start_date", start.isoformat())
        page.fill("#end_date", (start + timedelta(weeks=6)).isoformat())
        page.fill("#max_seats", "25")
        shot(page, "24_add_course_form")
        page.click("main form button[type=submit]")
        page.wait_for_load_state("networkidle")
        check("Admin created a new course", "created successfully" in page.content())
        shot(page, "25_course_created")
        page.locator("tr", has_text="CYB-210").locator("a:has-text('Edit')").click()
        page.fill("#max_seats", "30")
        shot(page, "26_edit_course")
        page.click("main form button[type=submit]")
        page.wait_for_load_state("networkidle")
        check("Admin updated course capacity", "updated successfully" in page.content())

        page.locator("tr", has_text="CYB-210").locator("button[title=Delete]").click()
        confirm_modal(page, "27_delete_course_dialog")
        check("Admin deleted the course", "deleted" in page.content())

        page.goto(BASE + "/admin/students")
        shot(page, "28_student_management")
        page.goto(BASE + "/admin/reservations?status=Pending")
        shot(page, "29_reservation_management_pending")
        page.locator("button:has-text('Approve')").first.click()
        page.wait_for_load_state("networkidle")
        check("Admin approved a pending reservation", "approved" in page.content())
        shot(page, "30_reservation_approved")
        page.goto(BASE + "/admin/reports")
        shot(page, "31_reports")

        print("API, errors and responsive layout")
        page.goto(BASE + "/api/health")
        check("API health reports database connected", '"database":"connected"' in page.content().replace(" ", ""))
        shot(page, "32_api_health", full=False)
        page.goto(BASE + "/does-not-exist")
        shot(page, "33_error_404", full=False)
        mobile = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
        mpage = mobile.new_page()
        mpage.goto(BASE + "/")
        shot(mpage, "34_mobile_landing", full=False)
        mpage.goto(BASE + "/courses/1")
        shot(mpage, "35_mobile_course_details", full=False)
        browser.close()

    passed = sum(ok for _, ok in results)
    print(f"\nEnd-to-end checks: {passed}/{len(results)} passed")
    (OUT / "e2e_results.txt").write_text(
        "\n".join(f"{'PASS' if ok else 'FAIL'}  {d}" for d, ok in results) + f"\n\n{passed}/{len(results)} passed\n",
        encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
