# ReviewLens AI — Sentiment Analysis

## Professional Training — Homework 5

**Author:** Alizada Mohammad  
**University:** Yunnan University  
**Major:** Software Engineering

## Introduction

ReviewLens AI is a containerized machine learning web application for analyzing English product reviews.

The application uses TF-IDF feature extraction and a Logistic Regression classifier developed with Scikit-learn.

## Features

- Positive and negative sentiment classification
- Model probability visualization
- Text input validation
- Low-confidence warning
- Prediction processing time
- Flask web interface
- REST API
- Docker containerization

## Training Dataset

The educational training dataset contains 60 manually prepared English product reviews, including 30 positive and 30 negative examples.

The complete preprocessing and classification pipeline is saved in models/model.joblib.

## Technologies

Python, Flask, Scikit-learn, Joblib, HTML, CSS and Docker.

## Installation

Build the Docker image:

`docker build -t reviewlens-ai:v1 .`

Run the container:

`docker run -d --name reviewlens-container -p 127.0.0.1:8084:5000 reviewlens-ai:v1`

Open http://localhost:8084 in a web browser.

## REST API

Endpoint: POST /api/predict

Example JSON input:

{"text": "This product is excellent"}

The API returns the predicted sentiment, model probabilities and processing time.

## Container Management

- List containers: `docker ps`
- View logs: `docker logs reviewlens-container`
- Stop: `docker stop reviewlens-container`
- Restart: `docker start reviewlens-container`

## Limitations

This project is designed for educational purposes. The training dataset is small and does not represent real-world language diversity.

The model supports only positive and negative sentiment. It does not reliably recognize sarcasm, neutral reviews or mixed sentiment.

No independent benchmark accuracy is claimed.

The Flask development server is intended for local demonstration, not production deployment.

## Testing Evidence

Actual Docker execution and application testing screenshots are collected in the screenshots directory.