"""Exercise the public interface using the Python standard library only."""

import json
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8086"


def call(path, method="GET", data=None, expected=200):
    request = Request(
        base + path,
        method=method,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    try:
        response = urlopen(request, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        body = response.read()
        if response.status != expected:
            raise RuntimeError(f"{method} {path} returned {response.status}: {body!r}")
        return json.loads(body) if body else None


health = call("/api/health")
assert health["database"] == "connected"
print("The API can read the tasks table.")

call("/api/tasks", "POST", {"title": "  "}, 400)
call("/api/tasks", "POST", {"title": "Bad date", "due_date": "2025-02-29"}, 400)
print("Invalid titles and dates were rejected.")

sample = {"title": "Automated API check", "due_date": "2030-01-01"}
task = call("/api/tasks", "POST", sample, 201)
path = f"/api/tasks/{task['id']}"
try:
    assert task in call("/api/tasks")
    assert call(path)["due_date"] == sample["due_date"]
    edited = call(path, "PUT", {"title": "Updated test", "priority": "high"})
    assert edited["due_date"] is None
    changed = call(path, "PATCH", {"status": "done"})
    assert changed["status"] == "done" and changed["priority"] == "high"
    assert changed == call(path)
    print("Created, retrieved, edited and completed a temporary task.")
finally:
    call(path, "DELETE", expected=204)
call(path, expected=404)
print("Deleted the temporary task and confirmed it is gone.")
