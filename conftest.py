import os
import allure
import pytest
from dotenv import load_dotenv
import shutil


# Load variables from .env
load_dotenv()

@pytest.fixture(scope="session", autouse=True)
def clean_videos_folder(request):
    # Remove old videos directory once before running tests (safe for parallel xdist runs)
    worker_id = getattr(request.config, "workerinput", {}).get("workerid", "master")
    if worker_id in ("master", "gw0") and os.path.exists("videos/"):
        shutil.rmtree("videos/", ignore_errors=True)

# Browser context setup (enable video recording for each test)
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
        # Directory where Playwright saves test video recordings
        "record_video_dir": "videos/"
    }


# Hook to track test failures and attach artifacts to Allure
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    # Check that the test failed during the call phase
    if report.when == 'call' and report.failed:
        # Retrieve Playwright Page object from test fixtures
        page = item.funcargs.get('page')

        if page:
            test_name = item.name.replace("/", "_").replace("::", "_")

            # 1. Attach page screenshot
            try:
                screenshot_bytes = page.screenshot(full_page=True)
                allure.attach(
                    screenshot_bytes,
                    name=f"Failure screenshot: {test_name}",
                    attachment_type=allure.attachment_type.PNG
                )
            except Exception as e:
                print(f"Failed to capture screenshot: {e}")

            # 2. Attach test video recording (aligned with the first try/except block)
            try:
                video = page.video
                if video:
                    video_path = video.path()
                    if video_path and os.path.exists(video_path):
                        with open(video_path, "rb") as video_file:
                            allure.attach(
                                video_file.read(),
                                name=f"Failure video: {test_name}",
                                attachment_type=allure.attachment_type.WEBM
                            )
            except Exception as e:
                print(f"Failed to attach video: {e}")