FROM python:3.13-slim

WORKDIR /app

# Install the libraries first, so Docker can reuse this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application and the trained model
COPY app.py model.joblib ./
COPY templates/ templates/

EXPOSE 5000

# Gunicorn is a production web server for Flask
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--access-logfile", "-", "app:app"]
