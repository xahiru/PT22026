import joblib
import pytest
from fastapi.testclient import TestClient

from app.main import MODEL, create_app
from app.text import book_text


@pytest.fixture(scope="module")
def client():
    with TestClient(create_app()) as api:
        yield api


def test_prediction_matches_saved_pipeline(client):
    assert client.get("/health").json() == {"status": "healthy", "model_loaded": True}
    book = {"title": "Orbital Rescue", "description": "A spaceship crew rescues astronauts on Mars."}
    response = client.post("/predict", json=book)
    assert response.status_code == 200
    model = joblib.load(MODEL)
    scores = model.predict_proba([book_text(**book)])[0]
    assert response.json() == {
        "predicted_genre": model.classes_[scores.argmax()], "confidence": pytest.approx(scores.max())
    }


@pytest.mark.parametrize("payload", [{}, {"title": "A"}, {"title": "  ", "description": "Story"},
                                     {"title": "A", "description": 123}])
def test_invalid_input(client, payload):
    assert client.post("/predict", json=payload).status_code == 422


@pytest.mark.parametrize("existing_artifact", [False, True], ids=["missing", "wrong-object"])
def test_unavailable_model(tmp_path, existing_artifact):
    path = tmp_path / "model.joblib"
    if existing_artifact:
        joblib.dump({}, path)
    with TestClient(create_app(path)) as client:
        health = client.get("/health")
        assert health.status_code == 503
        assert health.json()["model_loaded"] is False
        assert client.post("/predict", json={"title": "A", "description": "B"}).status_code == 503
