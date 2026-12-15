# Use official Python image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Python environment settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .

# Copy HTML templates
COPY templates/ ./templates/

# Copy trained machine learning model
COPY model/ ./model/

# Expose Flask application port
EXPOSE 5000

# Start Flask application
CMD ["python", "app.py"]