# Используем официальный образ Playwright для Python
FROM mcr.microsoft.com/playwright/python:latest

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файл с зависимостями
COPY requirements.txt .

# Устанавливаем зависимости Python
RUN pip install --no-cache-dir -r requirements.txt

# Устанавливаем браузеры Playwright (на всякий случай, если в образе версия обновилась)
RUN playwright install

# Копируем весь остальной код проекта в контейнер
COPY . .

# Команда по умолчанию при запуске контейнера (запуск pytest с Allure)
CMD ["pytest", "--alluredir=allure-results"]