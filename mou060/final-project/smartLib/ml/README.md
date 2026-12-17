# SmartLib genre prediction

The ML service suggests one of six genres for a book using its English title and description. The fitted model ships in `models/book_genre_model.joblib`. Start the service from the `ml` directory using Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Backend contract

Spring Boot can send JSON to `POST http://ml-service:8000/predict` on the shared Compose network. Both fields are required strings. After trimming whitespace, the title must contain 1–512 characters and the description 1–100,000. The following request and response were verified against local Uvicorn.

```json
{"title":"Orbital Rescue","description":"A spaceship crew rescues astronauts on Mars."}
```

```json
{"predicted_genre":"Science Fiction","confidence":0.5988723667492277}
```

`confidence` is the model's highest class probability. Calibration on library descriptions has yet to be measured. FastAPI returns HTTP 422 with a `detail` array for invalid input. If the model fails to load at startup, prediction returns HTTP 503 with `{"detail":"Genre model is unavailable"}`. Restart the service after restoring the artifact.

`GET /health` returns HTTP 200 with `{"status":"healthy","model_loaded":true}` when ready, or HTTP 503 with `{"status":"unavailable","model_loaded":false}`. Interactive API documentation is available at `/docs`.

## Docker and integration

From this directory, run `docker build -t smartlib-ml .` and `docker run --rm -p 8000:8000 smartlib-ml`. The Dockerfile copies the app and fitted pipeline and starts Uvicorn on all interfaces at port 8000. In the root Compose file the team should use service name `ml-service` and build context `./ml`. Inference needs no dataset, mounted volume, or environment variables.

The proposed backend contract uses a one-second connect timeout and three-second response timeout. The Spring Boot owner should confirm these budgets, forward the prediction to React, and handle timeout or HTTP 503 by keeping manual cataloguing available. The current checkout contains scaffolding for both callers and an empty Compose file. Docker Desktop successfully built and ran the image. The container reported healthy, and the published port served the prediction example above. End-to-end verification still requires the backend and frontend.

### Test the backend URL from a second container

From the `ml` directory run the isolated network test using Docker Compose:

```powershell
docker compose -p smartlib-network-test -f tests/compose.yaml up --build --exit-code-from client
docker compose -p smartlib-network-test -f tests/compose.yaml down
```

The client resolves `ml-service` by name and checks readiness, a real prediction, and HTTP 422 for an incomplete request. A second instance starts with an empty model directory so the client can check both HTTP 503 responses. The test uses its own network and publishes no host ports.

## Reproduce training and evaluation

The trainer verifies the SHA-256 of the original TSV before reading it. From this directory, use the same virtual environment as above.

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
New-Item -ItemType Directory -Force dataset | Out-Null
Invoke-WebRequest 'https://www.cs.cmu.edu/~dbamman/data/booksummaries.tar.gz' -OutFile dataset/booksummaries.tar.gz
tar -xzf dataset/booksummaries.tar.gz -C dataset booksummaries/booksummaries.txt
.\.venv\Scripts\python -m training.train dataset/booksummaries/booksummaries.txt
.\.venv\Scripts\python -m pytest -q
```

Training regenerates the saved pipeline, classification report and matrix. The test suite can also run directly against the included artifacts. See the [technical report](reports/technical-report.md) for data selection, attribution, evaluation and limitations.
