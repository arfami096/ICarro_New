# Playwright UI, API, A11y & Contract Test Automation Framework (ilCarro)

End-to-end **Playwright and API test automation framework** built with **Python** and **Pytest** for the **ilCarro** car-rental web application (`icarro-v1.netlify.app`).

## Tech Stack
- **Language:** Python 3.10+
- **Browser Automation:** Playwright (`pytest-playwright`, `expect`, `page.expect_response`)
- **Test Runner & Reporting:** Pytest + Allure Report (screenshots & `.webm` videos on failure)
- **API & Data:** `requests` / Playwright API requests, `Faker` data generators (`UserGenerator`, `CarGenerator`, `SearchDataGenerator`)

## Key Test Coverage & QA Practices
- **UI & POM:** Auth, registration, search with autocomplete & calendar, and car creation (`pages_playwright/`).
- **Hybrid UI + API & Contracts:** API client (`api/car_api.py`), UI vs Swagger city list checks (`test_contract.py`, `test_api_and_frontend_city_lists.py`).
- **UX & Accessibility (A11y):** `Tab` navigation order, `Enter` form submit, and `aria-invalid` validation checks.
- **Boundary & Security:** Password length boundaries, UI vs backend validation mismatches, and XSS/injection cases.
- **Failure Diagnostics:** Automatic screenshot and `.webm` video attachments in Allure (`conftest.py`).

## Run Tests
```bash
pip install -r requirements.txt
playwright install
pytest -v
```
