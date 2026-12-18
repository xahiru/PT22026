# Homework 5 - Containerize a Python Machine Learning Application

Student: NEHAL_20243120040
Chosen application: **Student Performance Prediction**

A scikit-learn model predicts a student's final exam score (0-100) from five inputs:
study hours per week, attendance %, previous exam score, sleep hours per night and
assignments completed. A Flask app provides a web form and a REST API, and the whole
application runs inside a Docker container.

## Files

| File | Purpose |
|------|---------|
| `train.py` | Generates a reproducible synthetic dataset (1,000 students), trains a `RandomForestRegressor`, saves the model |
| `model/student_model.joblib` | Trained model (test MAE 4.21 points, R^2 0.840) |
| `model/student_data.csv` | The training data |
| `app.py` | Flask app: web form `/`, REST API `POST /api/predict`, health check `/health` |
| `templates/index.html` | Web interface |
| `requirements.txt` | Python libraries |
| `Dockerfile` | `python:3.11-slim` image, served with gunicorn on port 5000 |

## Commands

```bash
# (Optional) retrain the model
python train.py

# Build and run
docker build -t student-predictor .
docker run -d --name student-predictor -p 5000:5000 student-predictor

# Access from the host: http://localhost:5000

# Test the REST API
curl -X POST http://localhost:5000/api/predict \
     -H "Content-Type: application/json" \
     -d '{"study_hours":12,"attendance":90,"previous_score":75,"sleep_hours":7.5,"assignments_done":9}'

# Inspect the container logs
docker logs student-predictor

# Stop and restart
docker stop student-predictor
docker start student-predictor
```

## Screenshots

See the `screenshots/` folder.
