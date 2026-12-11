# Sentiment Analysis with Docker

This project is Question 5: a Python machine-learning application that classifies text as positive or negative.

The application uses Flask for the web interface and scikit-learn for the machine-learning model.

<p align="center">
  <img src="screenshoots/img4.png" alt="Screenshot" width="600">
</p>

## Project structure

```text
05_ml_app/
├── app/
│   ├── app.py
│   ├── train_model.py
│   ├── model.joblib
│   └── templates/
│       └── index.html
├── container/
│   └── Dockerfile
├── screenshoots/
├── requirements.txt
└── README.md
```

## How it works

1. `train_model.py` trains a simple sentiment model.
2. The trained model is saved as `app/model.joblib`.
3. `app.py` loads the model and starts a Flask web application.
4. The user enters a sentence in the browser.
5. The model predicts `positive` or `negative`.

## Technologies

- Python
- Flask
- scikit-learn
- joblib
- Docker

## Train the model

From the `05_ml_app` folder, run:

```powershell
python app/train_model.py
```

This creates the trained model file:

```text
app/model.joblib
```

## Build the Docker image

```powershell
docker build -f container/Dockerfile -t sentiment-app .
```

## Run the application

```powershell
docker run -d --name sentiment-container -p 5000:5000 sentiment-app
```

The application is available at:

<http://localhost:5000>

## Test examples

Positive example:

```text
I really love this application!
```

Expected result:

```text
Positive
```

Negative example:

```text
This application is terrible and disappointing.
```

Expected result:

```text
Negative
```

## Container commands

List the running container:

```powershell
docker ps
```

View application logs:

```powershell
docker logs sentiment-container
```

Stop and restart the application:

```powershell
docker stop sentiment-container
docker start sentiment-container
```

Remove the container when finished:

```powershell
docker rm -f sentiment-container
```

## Screenshots

Screenshots of the running application, predictions, and Docker container are stored in the `screenshoots` folder.
