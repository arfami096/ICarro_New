import allure
import pytest
from playwright.sync_api import Page


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Search Module")
@allure.story("Positive Search")
@allure.severity(allure.severity_level.CRITICAL)
def test_search_car_by_city(page: Page, search_playwright_page):
    search_playwright_page.open()
    search_playwright_page.fill_city("Tel Aviv")

    # Move to next month and pick safe dates (e.g., 10th and 15th)
    search_playwright_page.select_dates_in_next_month(10, 15)

    search_playwright_page.submit_search()

    search_playwright_page.assert_results_are_present()
    assert search_playwright_page.get_cars_count() > 0, "Car list is empty"


@pytest.mark.ui
@pytest.mark.regression
@allure.epic("UI Testing (Playwright)")
@allure.feature("Search Module")
@allure.story("Negative Search")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.xfail(reason="Frontend blocks search for unknown city (requires autocomplete selection)")
def test_search_non_existent_city(page: Page, search_playwright_page):
    search_playwright_page.open()
    search_playwright_page.fill_city("NonExistentCity12345")

    # Select dates via calendar picker
    search_playwright_page.select_dates_in_calendar(25, 27)

    search_playwright_page.submit_search()
    search_playwright_page.assert_no_results()