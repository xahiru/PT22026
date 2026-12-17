# Homework 5 - Student Performance Prediction

## Description
A Flask web application that predicts an illustrative student final score from study hours, attendance percentage, and previous exam score.

## Machine learning
- Algorithm: Random Forest Regressor (Scikit-learn)
- Training script: `train.py`
- Model artifact: `model.pkl`
- Dataset: 800 generated demonstration samples. This is synthetic educational data, not real student records.
- Evaluation: Mean Absolute Error and R-squared are printed during training.

## Run with Docker
```powershell
docker build -t hosen-homework5:v1 .
docker run -d --name hosen-homework5 -p 5000:5000 hosen-homework5:v1
```
Open `http://localhost:5000`.

## Test
Use study hours `5`, attendance `90`, previous score `75`, then click Predict Score.

## Container tasks
```powershell
docker ps
docker logs hosen-homework5
docker stop hosen-homework5
docker start hosen-homework5
```

Copy the trained model to the project folder:
```powershell
docker cp hosen-homework5:/app/model.pkl .\model.pkl
```
