import allure
import pytest
from data.data_generator import UserGenerator

API_URL = "https://ilcarro-backend.herokuapp.com/v1/user/registration/usernamepassword"


@pytest.mark.api
@pytest.mark.regression
@allure.epic("iCarro Platform")
@allure.feature("User Registration API")
@allure.story("Duplicate Handling")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("API: Duplicate user registration attempt")
def test_api_registration_duplicate(page):
    user = UserGenerator.get_random_user()
    payload = {
        "username": user.email,
        "password": user.password,
        "firstName": user.name,
        "lastName": user.last_name,
    }

    with allure.step("Register initial user"):
        first_response = page.request.post(API_URL, data=payload)
        assert first_response.status in [200, 201], f"Failed to create initial user: {first_response.status}"

    with allure.step("Attempt duplicate registration with the same email"):
        duplicate_response = page.request.post(API_URL, data=payload)
        response_json = duplicate_response.json()

        allure.attach(
            str(response_json),
            name="Duplicate Response JSON",
            attachment_type=allure.attachment_type.JSON
        )

    with allure.step("Verify duplicate status code (expected 400 or 409)"):
        assert duplicate_response.status in [400, 409], (
            f"Expected status 400 or 409 for duplicate user, got {duplicate_response.status}. "
            f"Body: {response_json}"
        )