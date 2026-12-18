import logging
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app.text import book_text

MODEL = Path(__file__).resolve().parents[1] / "models" / "book_genre_model.joblib"


class Book(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=512)
    description: str = Field(min_length=1, max_length=100_000)


class Prediction(BaseModel):
    predicted_genre: str
    confidence: float = Field(ge=0, le=1)


def create_app(model_path: Path = MODEL) -> FastAPI:
    @asynccontextmanager
    async def lifespan(service):
        try:
            model = joblib.load(model_path)
            # Exercise the fitted vectorizer and classifier before declaring readiness.
            model.predict_proba(["startup readiness check"])
            service.state.model = model
        except Exception:
            logging.getLogger(__name__).exception("Genre model could not be loaded")
            service.state.model = None
        yield

    service = FastAPI(title="SmartLib genre prediction", version="1.0", lifespan=lifespan)

    @service.get("/health")
    def health():
        ready = service.state.model is not None
        return JSONResponse(
            {"status": "healthy" if ready else "unavailable", "model_loaded": ready},
            status_code=200 if ready else 503,
        )

    @service.post("/predict", response_model=Prediction)
    def predict(book: Book):
        model = service.state.model
        if model is None:
            raise HTTPException(503, "Genre model is unavailable")
        scores = model.predict_proba([book_text(book.title, book.description)])[0]
        best = scores.argmax()
        return Prediction(predicted_genre=model.classes_[best], confidence=float(scores[best]))

    return service


app = create_app()
