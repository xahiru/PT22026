FROM python:3.11-slim

LABEL org.opencontainers.image.title="homework6-task-api" \
      org.opencontainers.image.description="Flask REST API for the multi-container Task Management System" \
      org.opencontainers.image.source="https://github.com/Abudy512/PT22026"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "app:app"]
