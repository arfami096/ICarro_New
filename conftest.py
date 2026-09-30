import os
import allure
import pytest
from dotenv import load_dotenv
import shutil


# Загружаем переменные из .env
load_dotenv()

@pytest.fixture(scope="session", autouse=True)
def clean_videos_folder():
    # Удаляем старую папку с видео перед началом всех тестов, если она есть
    if os.path.exists("videos/"):
        shutil.rmtree("videos/")

# Настройка контекста браузера (включаем видеозапись для каждого тестов)
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
        # Путь, куда Playwright будет складывать видеозаписи тестов
        "record_video_dir": "videos/"
    }


# Хук для отслеживания падений тестов и прикрепления артефактов в Allure
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    # Проверяем, что тест упал на этапе выполнения (call)
    if report.when == 'call' and report.failed:
        # Получаем объект страницы Playwright из фикстур теста
        page = item.funcargs.get('page')

        if page:
            test_name = item.name.replace("/", "_").replace("::", "_")

            # 1. Прикрепляем скриншот экрана
            try:
                screenshot_bytes = page.screenshot(full_page=True)
                allure.attach(
                    screenshot_bytes,
                    name=f"Скриншот ошибки: {test_name}",
                    attachment_type=allure.attachment_type.PNG
                )
            except Exception as e:
                print(f"Не удалось сделать скриншот: {e}")

            # 2. Прикрепляем видеозапись теста
            try:
                video = page.video
                if video:
                    # Закрываем страницу/контекст, чтобы файл видео корректно записался на диск
                    video_path = video.path()
                    page.context.close()

                    if os.path.exists(video_path):
                        with open(video_path, "rb") as video_file:
                            allure.attach(
                                video_file.read(),
                                name=f"Видео падения: {test_name}",
                                attachment_type=allure.attachment_type.WEBM
                            )
            except Exception as e:
                print(f"Не удалось прикрепить видео: {e}")