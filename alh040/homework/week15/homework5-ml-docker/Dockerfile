# Homework 5 - Student Performance Prediction (scikit-learn + Flask)
FROM python:3.11-slim

WORKDIR /app

# Install the Python libraries first (better layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code, template and the trained model
COPY app.py train.py ./
COPY templates/ templates/
COPY model/ model/

EXPOSE 5000

# Serve the Flask app with gunicorn on port 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
