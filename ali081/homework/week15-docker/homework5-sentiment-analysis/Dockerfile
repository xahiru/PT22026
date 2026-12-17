FROM python:3.12-slim

LABEL maintainer="Alizada Mohammad"
LABEL description="Homework 5 - ReviewLens AI"

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py train_model.py ./
COPY templates/ templates/
COPY static/ static/

RUN python train_model.py

EXPOSE 5000

CMD ["python", "app.py"]