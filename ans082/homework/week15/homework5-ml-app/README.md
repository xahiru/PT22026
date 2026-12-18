# Homework 5 - Containerize a Python Machine Learning Application

**Chosen application: Email/SMS Spam Classification.** A scikit-learn model (TF-IDF + Naive Bayes or Logistic Regression, chosen by cross-validation) decides whether a message is spam or ham. A FastAPI app gives a web page and a REST API, and everything runs in one Docker container.

## Files
| Path | Purpose |
|---|---|
| `app/train.py` | Loads the dataset, compares two models with 5-fold CV, evaluates on a hold-out test set, saves the model |
| `app/spam_model.py` | Data loading and the prediction service (shared by training and the API) |
| `app/main.py` | FastAPI app: `/` web page, `POST /predict`, `GET /health`, `GET /model-info`, `/docs` |
| `app/index.html` | The web page served at `/` |
| `model/spam_model.joblib`, `model/metrics.json` | Trained model and its measured results |
| `data/` | Dataset (`sms.tsv`); `sample_messages.tsv` is a tiny demo file used only if the real data is missing |
| `requirements.txt`, `Dockerfile`, `.dockerignore` | Container definition |

## Dataset
SMS Spam Collection (5,574 English messages labelled ham/spam), by Tiago A. Almeida and Jose Maria Gomez Hidalgo, UCI Machine Learning Repository, https://doi.org/10.24432/C5CC84. Exact duplicate messages are removed before training.

## Requirements checklist
- [x] Simple scikit-learn model developed and trained (`app/train.py`)
- [x] Python app that accepts user input and returns a prediction (`app/main.py`)
- [x] FastAPI web interface and REST API
- [x] `requirements.txt`
- [x] `Dockerfile`
- [x] Image built and container run
- [x] Port mapped to the host (8084 -> 8000)
- [x] Tested in a browser and with an API client

## How to run (PowerShell, from this folder)
```
# 1. put the dataset in data\  (see "Get the dataset" below)

# 2. build the image
docker build -t spam-classifier:1.0 .

# 3. train INSIDE the container (same library versions as the final app); writes model\
docker run --rm -v "${PWD}\data:/app/data" -v "${PWD}\model:/app/model" spam-classifier:1.0 python train.py

# 4. rebuild so the image contains the trained model, then run it
docker build -t spam-classifier:1.0 .
docker run -d --name spam-api -p 8084:8000 spam-classifier:1.0
```
Open http://localhost:8084 (web page) or http://localhost:8084/docs (interactive API docs).

### Get the dataset
- Option A: download the zip from https://archive.ics.uci.edu/dataset/228/sms+spam+collection, extract the file `SMSSpamCollection` and put it in `data\`.
- Option B: `Invoke-WebRequest -Uri https://raw.githubusercontent.com/justmarkham/DAT8/master/data/sms.tsv -OutFile data\sms.tsv`

## Tasks
```
docker ps                                  # running container, port 8084->8000
docker logs spam-api                       # startup and one line per prediction
docker stop spam-api
docker start spam-api                      # restart, the model is still loaded
Invoke-RestMethod -Uri http://localhost:8084/predict -Method Post -ContentType "application/json" -Body '{"message":"WINNER! Claim your free prize now, text WIN to 80085"}'
Invoke-RestMethod -Uri http://localhost:8084/predict -Method Post -ContentType "application/json" -Body '{"message":"Are we still meeting for lunch tomorrow?"}'
Invoke-RestMethod -Uri http://localhost:8084/model-info
```

## Results
Measured by `app/train.py` inside the container and stored in `model/metrics.json` (also served at `/model-info`).

| Item | Value |
|---|---|
| Dataset | `sms.tsv`, 5,160 unique messages after removing duplicates (642 spam, 4,518 ham) |
| Split | stratified 80/20: 4,128 training, 1,032 hold-out test messages |
| Model selection (5-fold CV, spam F1, training data only) | Naive Bayes 0.9334, Logistic Regression 0.9342 -> **Logistic Regression** chosen |
| Hold-out accuracy | **0.9835** |
| Spam precision / recall / F1 | 0.9302 / 0.9375 / 0.9339 |
| Confusion matrix `[[TN, FP], [FN, TP]]` | `[[895, 9], [8, 120]]` (9 normal messages flagged, 8 spam missed) |

The final model is refit on all 5,160 messages before it is saved. The test split is used only for the numbers above, so they are an honest estimate for unseen messages. Very short or unusual spam can score lower (see `hw5-10-extra-example.png`, a lottery text scored 74% spam).

## Screenshots (in `screenshots/`)
| File | Shows |
|---|---|
| `hw5-01-dataset.png` | `dir data` with the dataset file |
| `hw5-02-training.png` | Training output with metrics and confusion matrix |
| `hw5-03-build.png` | Final `docker build` |
| `hw5-04-run-ps.png` | `docker run` and `docker ps` (8084->8000, healthy) |
| `hw5-05-ui-spam.png` | Web page classifying a spam message |
| `hw5-06-ui-ham.png` | Web page classifying a normal message |
| `hw5-07-api-call.png` | `Invoke-RestMethod` result or `/docs` |
| `hw5-08-logs.png` | `docker logs spam-api` with prediction lines |
| `hw5-09-stop-start.png` | `docker stop`, `docker start`, then a prediction again |
| `hw5-10-extra-example.png` | Extra example: a harder spam message with a lower probability |
