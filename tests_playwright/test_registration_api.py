import allure
import pytest

API_URL = "https://ilcarro-backend.herokuapp.com/v1/user/registration/usernamepassword"


@pytest.mark.api
@pytest.mark.regression
@allure.epic("iCarro Platform")
@allure.feature("User Registration API")
@allure.story("Server-side Contract & Input Validation")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("API: Register with whitespace username — expect 400 Bad Request")
@allure.description(
    """
    **Verify backend contract for /v1/user/registration/usernamepassword**

    Goal: Send POST request with whitespace (`"   "`) in `username` directly to backend, 
    bypassing UI validation, and verify server rejects payload with status 400.
    """
)
def test_api_registration_whitespace_username(page):
    payload = {
        "username": "   ",
        "password": "Password123!",
        "firstName": "John",
        "lastName": "Smith"
    }

    with allure.step("Prepare and attach JSON payload to report"):
        allure.attach(
            str(payload),
            name="Request Payload",
            attachment_type=allure.attachment_type.JSON
        )

    with allure.step("Send POST request to registration endpoint"):
        response = page.request.post(API_URL, data=payload)
        response_json = response.json()

        allure.attach(
            str(response_json),
            name="Response JSON Body",
            attachment_type=allure.attachment_type.JSON
        )

    with allure.step(f"Verify response status code (expected 400, got {response.status})"):
        assert response.status == 400, (
            f"Expected 400 Bad Request, got {response.status}. "
            f"Response body: {response_json}"
        )