# Homework 5: Student Performance Prediction (Flask + Scikit-learn in Docker)

The app predicts a student's final exam score from four inputs: study hours per week,
attendance, previous exam score, and sleep hours. A Random Forest model (Scikit-learn)
is trained inside the Docker image from generated data, then served by Flask and Gunicorn.

## Files
- `train_model.py`: generates the data, trains the model, saves `model/student_model.joblib`
- `app.py`: Flask web form, JSON API (`/api/predict`), and `/health`
- `templates/index.html`: the web page
- `requirements.txt`, `Dockerfile`, `.dockerignore`

## Run it (PowerShell, from this folder)

```powershell
# 1. Build the image (training happens during the build)
docker build -t student-ml .

# 2. Run the container (host port 8083 -> container port 5000)
docker run -d --name student-ml -p 8083:5000 student-ml

# 3. Check it is running
docker ps

# 4. Open http://localhost:8083 and click "Predict score"

# 5. Test the API
Invoke-RestMethod -Uri http://localhost:8083/api/predict -Method Post -ContentType "application/json" -Body '{"study_hours":20,"attendance":90,"previous_score":75,"sleep_hours":7}'
# or in the browser:
# http://localhost:8083/api/predict?study_hours=2&attendance=55&previous_score=35&sleep_hours=5

# 6. Inspect the logs (each prediction is logged)
docker logs student-ml

# 7. Stop and restart
docker stop student-ml
docker ps -a
docker start student-ml
docker ps

# 8. Copy the trained model out of the container (a deliverable)
docker cp student-ml:/app/model/student_model.joblib .\model\student_model.joblib
docker cp student-ml:/app/model/metrics.json .\model\metrics.json
```

If `pip install` is slow or fails during the build, use a PyPI mirror:
```powershell
docker build --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple -t student-ml .
```

If port 8083 is busy, change the left number, for example `-p 8093:5000`.

To remove everything afterwards: `docker rm -f student-ml`

## Screenshots to take (save them in `screenshots/`)
1. `docker build` finishing successfully (the training output line with Metrics is visible in the build log)
2. `docker ps` showing `student-ml` with `0.0.0.0:8083->5000/tcp`
3. The web page with a prediction result
4. A second prediction with weak inputs (for example 2, 55, 35, 5) showing "At risk"
5. The API test output (PowerShell or browser)
6. `docker logs student-ml` showing the predictions
7. `docker stop` / `docker start` and `docker ps` afterwards, then one more prediction
