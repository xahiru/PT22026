# Official Python Image
FROM python:3.11-slim

# Working Directory
WORKDIR /app

# Python Environment
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install Dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy Backend Application
COPY app.py .

# Expose Flask Port
EXPOSE 5000

# Start Flask API
CMD ["python", "app.py"]