# EduPredict - Student Performance Prediction

## Overview

EduPredict is a machine learning web application developed using Python, Flask and Scikit-learn. It predicts academic scores using a Random Forest Regressor and runs inside a Docker container.

## Features

- Interactive prediction dashboard
- Student performance estimation
- REST API
- Input validation
- Model evaluation metrics
- Docker deployment
- Application health endpoint

## Model Evaluation

| Metric | Result |
|---|---:|
| Training samples | 2400 |
| Testing samples | 600 |
| MAE | 4.984 |
| RMSE | 6.307 |
| R-squared | 0.812 |

The model uses synthetic demonstration data, not real student records. Predictions are intended for educational demonstration only.

## Technologies

Python 3.11, Flask, Scikit-learn, NumPy, Joblib, HTML, CSS, JavaScript and Docker.

## Local Execution

From the homework5 directory:

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe app.py

To regenerate the trained model:

    .venv\Scripts\python.exe train_model.py

## Docker Deployment

From the homework5 directory:

    docker build -t edupredict:1.0 .
    docker run -d --name edupredict -p 127.0.0.1:5000:5000 edupredict:1.0

Application URL: http://127.0.0.1:5000

## Container Management

    docker ps
    docker logs edupredict
    docker stop edupredict
    docker start edupredict

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Web dashboard |
| GET | /health | Health check |
| POST | /predict | Form prediction |
| POST | /api/predict | JSON prediction |

## Verification

- Model training and evaluation: Passed
- Input validation: Passed
- Docker image build: Passed
- Container execution: Passed
- Browser prediction: Passed
- REST API prediction: Passed
- Container stop and restart: Passed
- Health verification: Passed

The Flask development server is used for coursework demonstration, not production deployment.

## Screenshots

- [Prediction result](screenshots/01_prediction_result.png)
- [Running container](screenshots/02_docker_container.png)
- [Docker logs](screenshots/03_docker_logs.png)
- [Container restart](screenshots/04_container_restart.png)
- [Health check](screenshots/05_docker_health_check.png)

## Author

Jiarul
Software Engineering
Yunnan University
