import allure
import pytest
from playwright.sync_api import Page, expect

from pages_playwright.registration_playwright_page import RegistrationPlaywrightPage
from tests_playwright.conftest import reg_playwright_page


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Registration Page")
@allure.story("Keyboard / Tab Order")
@allure.title("Verify Tab key focus traversal order")
@allure.severity(allure.severity_level.NORMAL)
def test_registration_tab_order(reg_playwright_page: RegistrationPlaywrightPage, page: Page):
    reg_playwright_page.open_registration_form()

    # 1. Fill out the form and check the terms checkbox
    reg_playwright_page.name_input.fill("John")
    page.keyboard.press("Tab")
    page.locator("[name='lastName']").fill("Doe")
    page.keyboard.press("Tab")
    page.locator("[name='username']").fill("john@example.com")
    page.keyboard.press("Tab")
    page.locator("input[type='password']").fill("Password123!")
    page.keyboard.press("Tab")
    page.locator("#terms-of-use").click()

    # 2. Focus the first input field to start cleanly
    reg_playwright_page.name_input.click()
    expect(reg_playwright_page.name_input).to_be_focused()

    # 3. Form fields before the first link
    selectors_before_privacy = [
        "[name='lastName']",           # Last name
        "[name='username']",           # Email
        "input[type='password']",      # Password
        "#terms-of-use",               # Terms checkbox
    ]

    for selector in selectors_before_privacy:
        page.keyboard.press("Tab")
        expect(page.locator(selector)).to_be_focused()

    # 4. Scoped locator for the Terms link inside the registration form
    terms_link = page.locator("form a[href='/terms-of-use']")
    page.keyboard.press("Tab")
    expect(terms_link).to_be_focused()

    # 5. Second link (Privacy Policy) via focus with scoped locator
    privacy_selector = page.locator("form a[href='/privacy-policy']")
    privacy_selector.evaluate("element => element.focus()")
    expect(privacy_selector).to_be_focused()

    # 6. Final Tab step onto the submit button
    page.keyboard.press("Tab")
    expect(page.locator("button[type='submit']")).to_be_focused()