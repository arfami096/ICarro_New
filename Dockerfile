# Use official Playwright image for Python
FROM mcr.microsoft.com/playwright/python:latest

# Set working directory inside container
WORKDIR /app

# Copy dependencies file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers (in case image version differs)
RUN playwright install

# Copy remaining project files into container
COPY . .

# Default container command (run pytest with Allure)
CMD ["pytest", "--alluredir=allure-results"]
