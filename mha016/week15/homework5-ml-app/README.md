# Homework 5 - Containerize a Python Machine Learning Application

**Student:** Mhania Hatim (ID: 20243120016)
**Course:** Professional Training - Intermediate Level, Week 15
**Application chosen:** Student Performance Prediction

A Flask web application that uses a trained scikit-learn regression model to estimate a
student's final score (0-100) from six academic and lifestyle inputs. The model, the Flask
app and its REST API are all packaged into one Docker image.

![Student Performance Predictor](screenshots/03-home.png)

## What is inside

- A **synthetic dataset** of 600 student records generated with a fixed random seed.
- A **Random Forest Regressor** (scikit-learn) trained by `train.py`.
- A **Flask** app with a browser form and a JSON API (`POST /api/predict`).
- A **Dockerfile** that installs the dependencies, copies the trained model and runs the
  app with Gunicorn as a non-root user.
- The trained model file (`model/student_performance_model.joblib`, about 0.7 MB) and
  evaluation metrics (`model/metrics.json`) are included in the repository.

## Project structure

```
homework5-ml-app/
├── app.py                  # Flask app and JSON API
├── train.py                # Trains and evaluates the model
├── generate_data.py        # Creates data/student_performance.csv
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container image definition
├── .dockerignore
├── data/
│   └── student_performance.csv
├── model/
│   ├── student_performance_model.joblib
│   └── metrics.json
├── templates/index.html    # Browser interface
├── static/
│   ├── styles.css
│   └── app.js
├── screenshots/
└── README.md
```

## Dataset and model

The dataset is generated locally and is **synthetic**, created to demonstrate the full
ML-to-Docker workflow rather than to study real students. It contains:

| Column | Meaning | Range |
|---|---|---|
| `study_hours_per_week` | Focused study outside class | 1 - 35 |
| `attendance_rate` | Share of classes attended | 40 - 100% |
| `previous_score` | Most recent exam score | 35 - 100 |
| `assignments_completed` | Share of assignments submitted | 20 - 100% |
| `sleep_hours_per_night` | Average sleep per night | 3.5 - 10.5 h |
| `extracurricular_hours_per_week` | Sports, clubs and other activities | 0 - 16 h |
| `final_score` (target) | Final score to predict | 0 - 100 |

The relationships include diminishing returns from study time, a small attendance
threshold effect and a sleep optimum around 7.5 hours, so the data is not purely linear.
`train.py` trains a **Random Forest Regressor** (200 trees) and compares it with a
**Linear Regression** baseline on a 20% held-out test split. The Random Forest is saved
with joblib for deployment.

Evaluation on the test split (these are also stored in `model/metrics.json`):

| Model | MAE | RMSE | R² |
|---|---|---|---|
| Random Forest (deployed) | 3.05 | 3.80 | 0.859 |
| Linear Regression (baseline) | 3.31 | 4.30 | 0.821 |

> The exact numbers are written by the training run; re-run `train.py` to reproduce them.
> The metrics embedded in `model/metrics.json` are the source of truth shown in the app.

The model expects six numeric inputs and predicts a continuous score. The web UI converts
the score into a letter grade and an informal support band (`On track`, `Needs support`,
`At risk`). These are presentation helpers only and are not part of the training target.

## Run with Docker

Run from this `homework5-ml-app` folder:

```bash
# 1. Build the image
docker build -t mha016-ml-app:1.0 .

# 2. Run the container on host port 5001
docker run -d --name ml-app -p 5001:5000 mha016-ml-app:1.0

# 3. Check that it is running
docker ps
docker ps --filter "name=ml-app"

# 4. Open the browser UI
#    http://localhost:5001
```

The container exposes port 5000 internally; host port **5001** maps to it.

### Test the API

```bash
curl http://localhost:5001/health

curl -X POST http://localhost:5001/api/predict \
  -H "Content-Type: application/json" \
  -d '{"study_hours_per_week":14,"attendance_rate":88,"previous_score":72,"assignments_completed":85,"sleep_hours_per_night":7.5,"extracurricular_hours_per_week":4}'
```

Example response:

```json
{
  "prediction": 83.9,
  "grade": "A-",
  "band": { "label": "On track", "level": "good" },
  "model": "Random Forest Regressor",
  "inputs": {
    "study_hours_per_week": 14.0,
    "attendance_rate": 88.0,
    "previous_score": 72.0,
    "assignments_completed": 85.0,
    "sleep_hours_per_night": 7.5,
    "extracurricular_hours_per_week": 4.0
  }
}
```

The prediction value is illustrative; it depends on the trained model.

### Inspect logs, stop and restart

```bash
# Application and access logs
docker logs ml-app
docker logs -f ml-app

# Container status and health
docker ps
docker inspect --format '{{.State.Health.Status}}' ml-app

# Stop and restart the existing container
docker stop ml-app
docker start ml-app

# Remove and recreate it
docker rm -f ml-app
docker run -d --name ml-app -p 5001:5000 mha016-ml-app:1.0
```

### Troubleshooting

```bash
docker logs ml-app                         # see Flask/Gunicorn output
docker exec -it ml-app ls model            # confirm the trained model is in the image
curl http://localhost:5001/health          # should return {"status":"ok",...}
```

If port 5001 is already in use, run the container with another host port, for example
`-p 5002:5000`, and open `http://localhost:5002`.

## Run locally without Docker (optional)

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/macOS: source venv/bin/activate
pip install -r requirements.txt

python generate_data.py     # optional: regenerate the dataset
python train.py             # trains model/student_performance_model.joblib
python app.py               # serves http://127.0.0.1:5000
```

`app.py` reads the model path from the `MODEL_PATH` environment variable and defaults to
`model/student_performance_model.joblib`. It loads the model once at startup.

## API reference

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Browser interface |
| `GET` | `/health` | Container health check |
| `GET` | `/api/model-info` | Model metadata, feature ranges and test metrics |
| `POST` | `/api/predict` | Predict a final score from six numeric inputs |

`POST /api/predict` accepts either JSON or form data. Missing or out-of-range values
return HTTP 400 with an `errors` object keyed by field name. All prediction inputs must be
between the ranges listed in the dataset table above.

## Requirements covered

| Requirement | Implementation |
|---|---|
| Simple ML model using scikit-learn | `train.py`: Random Forest Regressor |
| Python app accepts input and returns a prediction | `app.py` + `templates/index.html` + `/api/predict` |
| Flask interface / REST API | Browser form plus JSON endpoint |
| `requirements.txt` | Root of the project |
| Dockerfile | Installs dependencies, copies model and app, runs as non-root |
| Build and run the image | `docker build` / `docker run` commands above |
| Port mapping | `-p 5001:5000` |
| Test via browser or API client | Screenshots and `curl` example above |
| Build and run, access from host, inspect logs, stop/restart, test prediction | Documented above and captured in the screenshots |

## Screenshots

| File | What it shows |
|---|---|
| `screenshots/01-docker-build.png` | `docker build` completing successfully |
| `screenshots/02-docker-ps.png` | Running `ml-app` container with port mapping 5001 -> 5000 |
| `screenshots/03-home.png` | Application home page in the browser |
| `screenshots/04-prediction.png` | Form filled in and a prediction displayed |
| `screenshots/05-api-response.png` | JSON response from `POST /api/predict` |
| `screenshots/06-container-logs.png` | `docker logs ml-app` showing startup and requests |
| `screenshots/07-restart.png` | Container stopped/restarted and the app still serving predictions |
| `screenshots/08-training-metrics.png` | Training output with MAE, RMSE and R² |

## Notes and limitations

- The dataset is synthetic, so the model has no real-world predictive validity. This
  project is about the machine-learning deployment workflow.
- The Random Forest was trained on the generated data; if you change
  `generate_data.py`, re-run `python train.py` before building the image.
- Gunicorn runs with one worker and four threads, which is sufficient for a classroom
  demo. For production traffic, increase workers or run behind a reverse proxy.
