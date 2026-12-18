"""FastAPI app: web page + REST API for the spam classifier."""
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from spam_model import ModelService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("spam-api")

app = FastAPI(title="Spam Classifier", version="1.0",
              description="Classifies a text message as spam or ham (not spam).")
service = ModelService()
PAGE = (Path(__file__).resolve().parent / "index.html").read_text(encoding="utf-8")

if service.ready:
    log.info("Model loaded: %s", service.metrics.get("model", "unknown"))
else:
    log.warning("No model file found. Run train.py first (see README).")


class Message(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000, description="The text message to classify")


class Prediction(BaseModel):
    label: str
    spam_probability: float
    confidence: float


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home() -> str:
    return PAGE


@app.get("/health")
def health() -> dict:
    return {"status": "ok" if service.ready else "model_missing", "model_loaded": service.ready}


@app.get("/model-info")
def model_info() -> dict:
    if not service.ready:
        raise HTTPException(status_code=503, detail="Model not loaded. Train it first.")
    return service.metrics


@app.post("/predict", response_model=Prediction)
def predict(body: Message) -> dict:
    text = body.message.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Message must not be blank.")
    if not service.ready:
        raise HTTPException(status_code=503, detail="Model not loaded. Train it first.")
    result = service.predict(text)
    log.info("predict label=%s spam_probability=%.4f chars=%d", result["label"], result["spam_probability"], len(text))
    return result
