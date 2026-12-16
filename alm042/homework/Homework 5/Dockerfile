FROM python:3.11-slim

LABEL org.opencontainers.image.title="homework5-student-performance" \
      org.opencontainers.image.description="Containerized Flask and scikit-learn student performance predictor" \
      org.opencontainers.image.source="https://github.com/Abudy512/PT22026"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py train_model.py ./
COPY data ./data
COPY model ./model
COPY templates ./templates
COPY static ./static

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "app:app"]
