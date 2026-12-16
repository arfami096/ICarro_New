from playwright.sync_api import Page, expect
import allure
from pages_playwright.base_playwright_page import BasePlaywrightPage


class SearchPlaywrightPage(BasePlaywrightPage):
    def __init__(self, page: Page):
        super().__init__(page)
        # --- SEARCH FORM LOCATORS ---
        self.city_input = page.locator("#city")
        self.dates_input = page.locator("#dates")  # date picker input locator
        self.yalla_btn = page.locator("button[type='submit']")

        # --- SEARCH RESULTS LOCATORS ---
        self.car_cards = page.locator(".car-container, .car-card, [data-testid='car-item']")
        self.no_results_message = page.locator(".no-results, :text('No cars found')")

        self.calendar_popover = page.locator(".daterange-popover, .rdrCalendar")
        self.next_month_btn = page.locator(".rdrNextButton")

    # --- NAVIGATION ---
    @allure.step("Open Search page")
    def open(self):
        self.open_url("/search")
        return self

    # --- SEARCH FORM ACTIONS ---
    @allure.step("Enter and confirm city: {city}")
    def fill_city(self, city: str):
        # Clear input and type city name with a slight delay
        self.city_input.click()
        self.city_input.fill("")
        self.city_input.press_sequentially(city, delay=100)

        # Wait for autocomplete suggestions and select the first option
        try:
            # Wait for dropdown suggestion items to appear
            dropdown_option = self.page.locator(".pac-item, .dropdown-menu li, div[role='option'], ul li").first
            dropdown_option.wait_for(state="visible", timeout=4000)
            dropdown_option.click()
        except Exception:
            # Fallback: confirm selection via keyboard if dropdown is not shown
            self.page.keyboard.press("ArrowDown")
            self.page.keyboard.press("Enter")

        return self

    @allure.step("Select dates: {dates_range}")
    def fill_dates(self, dates_range: str):
        self.dates_input.fill("")
        self.dates_input.press_sequentially(dates_range, delay=30)
        return self

    @allure.step("Click search submit button (Yalla!)")
    def submit_search(self):
        self.yalla_btn.click()
        expect(self.yalla_btn).not_to_contain_text("Loading...", timeout=20000)
        return self

    @allure.step("Perform full search for city: {city}")
    def search_car_by_city(self, city: str):
        self.fill_city(city)
        self.submit_search()
        return self

    # --- RESULTS ASSERTIONS ---
    @allure.step("Get count of matching cars")
    def get_cars_count(self) -> int:
        return self.car_cards.count()

    @allure.step("Verify car results list is visible")
    def assert_results_are_present(self):
        expect(self.car_cards.first).to_be_visible(timeout=10000)
        return self

    @allure.step("Verify car with title is present: {car_name}")
    def assert_car_present_by_name(self, car_name: str):
        car_element = self.page.locator(f"text={car_name}")
        expect(car_element).to_be_visible(timeout=5000)
        return self

    @allure.step("Verify empty results message")
    def assert_no_results(self):
        expect(self.no_results_message).to_be_visible(timeout=5000)
        return self

    # --- CALENDAR ACTIONS ---
    @allure.step("Open calendar by clicking dates input")
    def open_calendar(self):
        self.dates_input.click()
        expect(self.calendar_popover).to_be_visible(timeout=3000)
        return self

    @allure.step("Select calendar day: {day_number}")
    def click_day(self, day_number: int):
        xpath = f"//button[contains(@class, 'rdrDay') and not(contains(@class, 'rdrDayPassive')) and not(contains(@class, 'rdrDayDisabled')) and .//*[text()='{day_number}']]"
        day_locator = self.page.locator(xpath)
        day_locator.first.click()
        return self

    @allure.step("Select date range in calendar (current month)")
    def select_dates_in_calendar(self, start_day: int, end_day: int):
        self.open_calendar()
        self.click_day(start_day)
        self.click_day(end_day)
        return self

    @allure.step("Get currently displayed calendar month")
    def get_current_month(self) -> str:
        month_locator = self.page.locator(".rdrMonthName, .rdrMonth")
        return month_locator.first.inner_text().strip()

    @allure.step("Click next month button in calendar")
    def click_next_month(self):
        next_btn = self.page.locator(".rdrNextButton")
        next_btn.click()
        return self

    @allure.step("Click previous month button in calendar")
    def click_prev_month(self):
        # Fixed selector typo (.rdrPprevButton -> .rdrPrevButton)
        prev_btn = self.page.locator(".rdrPrevButton")
        prev_btn.click()
        return self

    @allure.step("Wait for calendar month to change")
    def wait_for_month_to_change(self, old_month: str):
        month_locator = self.page.locator(".rdrMonthName, .rdrMonth").first
        expect(month_locator).not_to_have_text(old_month, timeout=5000)
        return self

    @allure.step("Verify car presence by serial number in link: {serial_number}")
    def assert_car_present_by_serial_number(self, serial_number: str):
        # Locate link whose URL contains the serial number
        car_element = self.page.locator(f"a[href*='/cars/{serial_number}']")
        expect(car_element).to_be_visible(timeout=5000)
        return self

    def interact_with_broken_filter_form(self):
        # Ishchem slomannuyu vkladku/formu filtera i pytaemsya s ney vzaimodeistvovat
        broken_filter_tab = self.page.locator(".nav-tab-filter, div.nav-tab:has-text('filter')").first
        # Pytaemsya kliknut, hotya znaem, chto forma polomana i nikakoy reakcii ne budet
        broken_filter_tab.click(timeout=3000)

        # Mozhno takzhe popytatsya proverit, chto poyavilsya nuzhnyy element,
        # no tak kak on sloman, Playwright sgeneriruet AssertionError i zafiksiruet bug.
        expect(self.page.locator(".some-non-existent-filtered-results")).to_be_visible(timeout=3000)

    def select_dates_in_next_month(self, start_day: int, end_day: int):
        with allure.step(f"Vybor diapazona dat v sleduyushchem mesyace: {start_day} - {end_day}"):
            # Otkryvaem kalendar'
            self.page.locator("input[id='dates']").click()

            # Nazhimaem knopku perehoda na sleduyushchiy mesyats
            next_month_button = self.page.locator("button.rdrNextPrevButton.rdrNextButton").first
            next_month_button.click()

            # Vybor nachal'nogo dnya
            start_date_locator = self.page.locator(
                f"//button[contains(@class, 'rdrDay') and not(contains(@class, 'rdrDayDisabled'))]//*[text()='{start_day}']"
            ).first
            start_date_locator.click()

            # Vybor konechnogo dnya
            end_date_locator = self.page.locator(
                f"//button[contains(@class, 'rdrDay') and not(contains(@class, 'rdrDayDisabled'))]//*[text()='{end_day}']"
            ).first
            end_date_locator.click()