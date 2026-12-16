import pytest
import allure

API_URL = "https://ilcarro-backend.herokuapp.com/v1/user/registration/usernamepassword"


@pytest.mark.api
@pytest.mark.regression
@allure.epic("API Compliance & Bug Tracking")
@allure.feature("Registration Validation Mismatches")
@allure.story("UI vs Backend Min Length Mismatch")
@allure.severity(allure.severity_level.NORMAL)
@allure.issue("BUG-UI-01", "UI says minimum 6 symbols, but backend requires 8")
@pytest.mark.parametrize("length", [6, 7])
def test_ui_backend_min_length_mismatch(page, length):
    """
    Verify password minimum length mismatch between UI and Backend:
    UI states 'minimum 6 characters', while backend returns 400 Bad Request
    due to requiring at least 8 characters.
    """
    with allure.step(f"Generate password of length {length}"):
        password = "Aa1!" + "a" * (length - 4)
        payload = {
            "username": f"test_min_mismatch_{length}_{hash(password)}@test.com",
            "password": password,
            "firstName": "John",
            "lastName": "Smith"
        }

    with allure.step("Send POST registration request"):
        response = page.request.post(API_URL, data=payload)
        response_json = response.json() if response.status != 500 else response.text

    with allure.step(f"Verify backend response (expects 400 due to 8-char requirement)"):
        # If UI or backend is updated to match 6 characters,
        # this assertion will fail, signaling the bug is resolved.
        assert response.status == 400, (
            f"Expected status 400 (backend currently requires 8 characters), "
            f"got {response_json}. BUG-UI-01 may be fixed!"
        )


@pytest.mark.api
@pytest.mark.regression
@allure.epic("API Compliance & Bug Tracking")
@allure.feature("Security & Input Constraints")
@allure.story("Missing Max Length Validation")
@allure.severity(allure.severity_level.MINOR)
@allure.issue("BUG-SEC-02", "Missing max length validation on password (accepts 500+ chars)")
def test_password_max_length_absence(page):
    """
    Verify lack of maximum password length limit (Max Length):
    Backend accepts a 500-character password and returns 200 OK.
    """
    with allure.step("Generate 500-character password"):
        long_password = "Aa1!" + "a" * 496
        payload = {
        "username": f"test_max_absence_{hash(long_password)}@test.com",
            "password": long_password,
            "firstName": "John",
            "lastName": "Smith"
        }

    with allure.step("Send POST request with 500-character password"):
        response = page.request.post(API_URL, data=payload)
        response_json = response.json() if response.status != 500 else response.text

    with allure.step("Verify backend behavior for 500-character password"):
        # If a maxLength limit (e.g., 128) is added, status will become 400,
        # alerting to the behavior change.
        assert response.status == 200, (
            f"Expected status 200 (current backend behavior without max length), "
            f"got {response.status}. Response: {response_json}"
        )
