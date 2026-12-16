import re

import allure
import pytest
from playwright.sync_api import Page, expect, TimeoutError
from pages_playwright.login_playwright_page import LoginPlaywrightPage
import os
from dotenv import load_dotenv

load_dotenv()

# Read credentials from .env
VALID_EMAIL = os.getenv("USER_EMAIL")
VALID_PASSWORD = os.getenv("USER_PASSWORD")


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Navigation")
@allure.title("Direct navigation to login form")
@allure.severity(allure.severity_level.NORMAL)
def test_navigation_to_login(page: Page, login_playwright_page: LoginPlaywrightPage):
    with allure.step("Open login page via URL"):
        login_playwright_page.open_login_form()

    with allure.step("Verify email input is visible"):
        expect(login_playwright_page.email_input).to_be_visible()


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Positive Login")
@allure.title("Successful login with valid credentials")
@allure.severity(allure.severity_level.BLOCKER)
def test_successful_login(page: Page, login_playwright_page: LoginPlaywrightPage):
    with allure.step("Open login form"):
        login_playwright_page.open_login_form()

    with allure.step("Enter valid email and password"):
        login_playwright_page.fill_email(VALID_EMAIL)
        login_playwright_page.fill_password(VALID_PASSWORD)

    with allure.step("Click login submit button"):
        login_playwright_page.submit_login()

    with allure.step("Dismiss login success modal (click 'OK')"):
        ok_button = page.locator("button:text('OK')").or_(page.locator("text='OK'"))
        if ok_button.is_visible(timeout=5000):
            ok_button.click()

    with allure.step("Verify login succeeded (Log out button visible)"):
        logout_btn = page.locator("text='Log out'").or_(page.locator("button:has-text('Log out')"))
        expect(logout_btn).to_be_visible(timeout=5000)


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Negative Login - Invalid Credentials")
@allure.title("Login with invalid, empty credentials, and malformed email")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.parametrize("email, password, expected_error, should_submit", [
    ("nonexistent_user@example.com", "ValidPassword123!", "Login or password incorrect", True),
    ("valid_user@example.com", "WrongPassword!", "Login or password incorrect", True),
    ("", "ValidPassword123!", "Email is required", False),
    ("test_wrong@example.com", "", "Password is required", False),
    ("plain-string-without-at", "ValidPassword123!", "Wrong email format", False),
    ("", "", "Email is required", False),
])
def test_login_invalid_credentials(login_playwright_page, email, password, expected_error, should_submit):
    with allure.step("Open login form"):
        login_playwright_page.open_login_form()

    with allure.step(f"Enter email: '{email}' and password"):
        login_playwright_page.email_input.click()
        if email:
            login_playwright_page.fill_email(email)

        login_playwright_page.password_input.click()
        if password:
            login_playwright_page.fill_password(password)

        login_playwright_page.remove_focus()

    with allure.step("Verify submit button state and submit form"):
        if should_submit:
            login_playwright_page.submit_login()
        else:
            login_playwright_page.assert_submit_button_disabled(disabled=True)

    with allure.step(f"Verify error message: '{expected_error}'"):
        login_playwright_page.assert_error_message(expected_error)


@pytest.mark.ui
@pytest.mark.security
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Security & Input Sanitization")
@allure.title("Security: Login form resilience against XSS payload in email")
@allure.severity(allure.severity_level.CRITICAL)
def test_login_security_xss_resilience(login_playwright_page: LoginPlaywrightPage):
    xss_payload = "<script>alert('xss_test')</script>"

    with allure.step("Open login form"):
        login_playwright_page.open_login_form()

    with allure.step("Enter XSS payload into email field"):
        login_playwright_page.fill_email(xss_payload)
        login_playwright_page.fill_password("ValidPassword123!")
        login_playwright_page.remove_focus()

    with allure.step("Verify input is sanitized/rejected with format error"):
        login_playwright_page.assert_error_message("Wrong email format")


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("UI State Consistency")
@allure.title("Bug: Auth state consistency between header and footer")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.xfail(
    reason="BUG-001: Auth state is not synced. Header shows Log out while footer still displays Log in."
)
def test_footer_auth_state_consistency(page: Page, login_playwright_page: LoginPlaywrightPage):
    with allure.step("Open login form and sign in with valid credentials"):
        login_playwright_page.open_login_form()
        login_playwright_page.fill_email(VALID_EMAIL)
        login_playwright_page.fill_password(VALID_PASSWORD)
        login_playwright_page.submit_login()

    with allure.step("Scroll down to page footer"):
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

    with allure.step("Verify Log in button state in footer"):
        footer_login_btn = page.locator("footer text='Log in', .footer text='Log in'")
        expect(footer_login_btn).not_to_be_visible()


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Session Management & Modals")
@allure.title("Session persistence after page reload before closing success modal")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.xfail(
    reason="BUG: Reloading before dismissing login success modal resets session state."
)
def test_session_refresh_before_modal_close(page: Page, login_playwright_page: LoginPlaywrightPage):
    with allure.step("Open login form and sign in"):
        login_playwright_page.open_login_form()
        login_playwright_page.fill_email(VALID_EMAIL)
        login_playwright_page.fill_password(VALID_PASSWORD)
        login_playwright_page.submit_login()

    with allure.step("Wait for success modal, then reload page without clicking OK"):
        success_modal = page.locator("text='Logged in success', div:has-text('Logged in success')")
        expect(success_modal).to_be_visible()
        page.reload(wait_until="networkidle")

    with allure.step("Verify session persisted after reload"):
        logout_btn = page.locator("text='Log out'").or_(page.locator("button:has-text('Log out')"))
        expect(logout_btn).to_be_visible()


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Session Management & Modals")
@allure.title("Session persistence after reload on Search page (with modal dismissed)")
@allure.severity(allure.severity_level.CRITICAL)
def test_successful_session_persistence_after_modal_dismiss(page: Page, login_playwright_page: LoginPlaywrightPage):
    with allure.step("Sign in"):
        login_playwright_page.open_login_form()
        login_playwright_page.fill_email(VALID_EMAIL)
        login_playwright_page.fill_password(VALID_PASSWORD)
        login_playwright_page.submit_login()

    with allure.step("Click 'OK' on success modal and wait for navigation to Search page"):
        ok_button = page.locator("button:text('OK')").or_(page.locator("text='OK'"))
        with page.expect_navigation(url=re.compile(r".*search.*")):
            ok_button.click()

    with allure.step("Reload page (page.reload)"):
        page.reload(wait_until="networkidle")

    with allure.step("Verify user remains authenticated after reload"):
        logout_btn = page.locator("text='Log out'").or_(page.locator("button:has-text('Log out')"))
        expect(logout_btn).to_be_visible(timeout=5000)


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Advanced Negative Validation & Security")
@allure.title("Invalid login matrix: frontend validation, backend response, and session safety")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.parametrize("email_template, password_template", [
    ("test@domain", "ValidPassword123!"),
    ("VALID_EMAIL", "123"),
])
def test_login_advanced_negative_validation(page: Page, login_playwright_page: LoginPlaywrightPage, email_template, password_template):
    email = VALID_EMAIL if email_template == "VALID_EMAIL" else email_template
    password = VALID_PASSWORD if password_template == "VALID_PASSWORD" else password_template

    with allure.step("Open login form"):
        login_playwright_page.open_login_form()

    with allure.step(f"Enter email: '{email}' and password"):
        login_playwright_page.fill_email(email)
        login_playwright_page.fill_password(password)
        login_playwright_page.remove_focus()

    with allure.step("Check submit button state (client-side validation)"):
        submit_btn = page.locator("button:has-text('Y’alla!')")
        is_disabled = submit_btn.is_disabled()

        if is_disabled:
            allure.attach("Frontend blocked form submission for this input", name="Validation Info")
            login_playwright_page.assert_error_message()
            return

    with allure.step("Submit form to backend if button is enabled"):
        submit_btn.click()

    with allure.step("Verify error modal appears and dismiss it"):
        ok_button = page.locator("button:text('OK')").or_(page.locator("text='OK'"))
        if ok_button.is_visible(timeout=4000):
            ok_button.click()

    with allure.step("Final guard: ensure user is NOT authenticated (no Log out)"):
        logout_btn = page.locator("text='Log out'").or_(page.locator("button:has-text('Log out')"))

        if logout_btn.is_visible(timeout=2000):
            pytest.fail("CRITICAL SECURITY BUG: Backend authenticated user with invalid credentials!")

        expect(page).to_have_url(re.compile(r".*login.*"))


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Login Module")
@allure.story("Edge Cases & UX Validation")
@allure.title("Login with leading/trailing whitespace in valid email (trimming check)")
@allure.severity(allure.severity_level.NORMAL)
def test_login_email_spaces_trimming_success(page: Page, login_playwright_page: LoginPlaywrightPage):
    with allure.step("Open login form"):
        login_playwright_page.open_login_form()

    with allure.step(f"Enter email with surrounding spaces: ' {VALID_EMAIL} ' and valid password"):
        email_with_spaces = f" {VALID_EMAIL} "
        login_playwright_page.fill_email(email_with_spaces)
        login_playwright_page.fill_password(VALID_PASSWORD)
        login_playwright_page.submit_login()

    with allure.step("Dismiss login success modal (click 'OK')"):
        ok_button = page.locator("button:text('OK')").or_(page.locator("text='OK'"))
        if ok_button.is_visible(timeout=5000):
            ok_button.click()

    with allure.step("Verify whitespace trimming worked and user is logged in (Log out visible)"):
        logout_btn = page.locator("text='Log out'").or_(page.locator("button:has-text('Log out')"))
        expect(logout_btn).to_be_visible(timeout=5000)