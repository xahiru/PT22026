"""Check the public ML contract from a separate Compose container."""
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def call(service, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    request = Request(f"http://{service}:8000/{path}", data=data,
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=3) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        with error:
            return error.code, json.load(error)


if __name__ == "__main__":
    book = {"title": "Orbital Rescue", "description": "A spaceship crew rescues astronauts on Mars."}
    assert call("ml-service", "health") == (200, {"status": "healthy", "model_loaded": True})
    status, prediction = call("ml-service", "predict", book)
    assert status == 200 and prediction["predicted_genre"] == "Science Fiction", prediction
    assert 0 <= prediction["confidence"] <= 1
    status, error = call("ml-service", "predict", {"title": "Missing description"})
    assert status == 422 and isinstance(error["detail"], list)
    # The missing-model service intentionally never passes its readiness check.
    deadline = time.monotonic() + 30
    while True:
        try:
            health = call("missing-model", "health")
            break
        except URLError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.25)
    assert health == (503, {"status": "unavailable", "model_loaded": False})
    assert call("missing-model", "predict", book) == (503, {"detail": "Genre model is unavailable"})
    print("Verified prediction, validation and missing-model responses over the Compose network.")
