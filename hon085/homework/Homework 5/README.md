# Homework 5 · Student performance prediction

Studyline runs a Flask web page and JSON API in one Python container. A scikit-learn model estimates a final exam score from a study profile. All examples are fictional. This exercise cannot assess a real student's ability or show the causal effect of extra study.

## 1. Build and run

Open PowerShell in this folder with Docker Desktop running in Linux container mode. Run these commands once.

```powershell
docker build -t hon085-predictor .
docker run -d --name hon085-predictor -p 127.0.0.1:8085:5000 hon085-predictor
docker ps --filter "name=hon085-predictor"
```

The container runs Gunicorn on port 5000. Docker publishes it to this computer on port 8085. If the container already exists from a previous session, use `docker start hon085-predictor`.

## 2. Try a prediction

Open [Studyline](http://127.0.0.1:8085/) and select **Predict score**. With the default values below, expect **73.9 / 100**. Change weekly study time to **20** and select **Predict score** again. The estimate changes to **79.3**. The chart holds the three other inputs fixed. Choose **Reset** to restore the original example.

| Field | Meaning | Allowed range | Example |
| --- | --- | --- | --- |
| `hours` | Weekly study time | 0–30 hours | 12 |
| `attendance` | Classes attended | 0–100% | 90 |
| `coursework` | Mean coursework grade | 0–100% | 84 |
| `previous` | Previous exam grade | 0–100% | 72 |

You can also test from PowerShell. The API returns `prediction` and seven points in `curve`. Missing fields, unexpected fields and out-of-range values return HTTP 400.

```powershell
Invoke-RestMethod http://127.0.0.1:8085/health
$body = @{hours=12; attendance=90; coursework=84; previous=72} | ConvertTo-Json
$result = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8085/api/predict -ContentType 'application/json' -Body $body
$result.prediction
```

## 3. Inspect and restart

```powershell
docker logs --tail 20 hon085-predictor
docker stop hon085-predictor
docker start hon085-predictor
docker ps --filter "name=hon085-predictor"
docker exec hon085-predictor python -m unittest -v
```

Allow a few seconds for startup, then repeat the prediction. The saved model is part of the image, so the same inputs give the same result. Capture the running container and the updated browser score as evidence. To remove only this container after the demonstration, use `docker rm -f hon085-predictor`.

## 4. Understand and reproduce the model

- `train.py` uses random seed 85 to create 480 synthetic examples. Its input ranges and scoring rule are visible in `examples()`. No student files or downloads are needed.
- Scikit-learn fits a linear regression on 384 examples. On the other 96 examples, mean absolute error is **3.62 points**. This measures agreement with the simulated scoring rule only.
- `model.json` holds the fitted intercept, named coefficients and evaluation summary. `app.py` computes the intercept plus each input times its learned weight, limits the result to 0–100 and reports one decimal place. Requests require no retraining or storage.
- `test_app.py` checks the interface, validation, predictions, allowed ranges and regeneration of the saved parameters. Browser code is in `templates/` and `static/`.

To regenerate the model locally with Python 3.12, use an isolated environment. Rebuild the image and recreate the container if you change the model.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe -m unittest -v
```
