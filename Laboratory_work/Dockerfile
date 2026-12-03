FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ .
# Запускаем специальный скрипт для докера (без GUI)
CMD ["python", "-u", "headless_app.py"]