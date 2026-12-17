# Homework 5: Student Performance Predictor (Flask + scikit-learn in Docker)

A machine learning app packaged in Docker. A Random Forest model predicts whether a
student is likely to pass, based on study hours per week, attendance, and the previous
exam score. The model is served by Flask and gunicorn.

## Files

| File | Purpose |
|---|---|
| `train_model.py` | Creates the dataset (`data/students.csv`), trains the model, saves `model.pkl` and `metrics.json` |
| `app.py` | Flask web app, REST API (`/api/predict`), and health check (`/health`) |
| `model.pkl` | The trained Random Forest model (test accuracy 0.88) |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Builds the image and retrains the model inside it |
| `screenshots/` | Build, run, prediction, API, and log screenshots |

## Build and run

```
docker build -t student-predictor .
docker run -d --name student-predictor -p 5000:5000 student-predictor
```

Open http://localhost:5000

## API example

```
curl -X POST http://localhost:5000/api/predict -H "Content-Type: application/json" \
  -d '{"study_hours": 25, "attendance": 90, "previous_score": 80}'
```

Response: `{"pass_probability": 0.979, "prediction": "Likely to pass"}`

## Stop and clean up

```
docker stop student-predictor
docker rm student-predictor
```
