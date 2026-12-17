# Student Performance Prediction

## Overview
A Machine Learning application that predicts student exam performance based on study hours, attendance, and previous exam scores.

## Technologies Used
- Python 3.11
- Scikit-learn
- Flask
- NumPy
- Joblib
- Docker

## Project Files
- `app.py` – Flask web application
- `train_model.py` – Machine Learning model training
- `student_model.pkl` – Trained model
- `requirements.txt` – Python dependencies
- `Dockerfile` – Docker configuration
- `screenshots/` – Application and container screenshots

## How to Run

Build the Docker image:

```bash
docker build -t student-performance .
```

Run the container:

```bash
docker run -d -p 5000:5000 --name student-prediction student-performance
```

Open in browser:

http://localhost:5000

## Input Parameters
1. Study Hours
2. Attendance
3. Previous Score

## Output
The application predicts the student's exam score out of 100.

## Testing
The application was successfully tested in Docker. A sample prediction returned 69.06/100.
