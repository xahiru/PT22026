"""Ownership rules for tasks."""

from tests.helpers import PASSWORD, bearer, login, register


def _create(client, token, title="Prepare Docker demonstration", **extra):
    payload = {
        "title": title,
        "description": "Verify all services and persistence.",
        "priority": "high",
        "status": "in_progress",
        "due_date": "2026-12-20",
    }
    payload.update(extra)
    return client.post("/api/tasks", json=payload, headers=bearer(token))


def test_user_can_create_and_list_own_tasks(client):
    register(client)
    token = login(client)
    created = _create(client, token)
    assert created.status_code == 201
    body = created.json()
    assert body["title"] == "Prepare Docker demonstration"
    assert body["status"] == "in_progress"
    assert "user_id" not in body

    listed = client.get("/api/tasks", headers=bearer(token))
    assert listed.status_code == 200
    page = listed.json()
    assert page["total"] == 1
    assert page["items"][0]["id"] == body["id"]

    summary = client.get("/api/tasks/summary", headers=bearer(token))
    assert summary.status_code == 200
    assert summary.json() == {"total": 1, "todo": 0, "in_progress": 1, "completed": 0}


def test_tasks_require_authentication(client):
    assert client.get("/api/tasks").status_code == 401
    assert client.post("/api/tasks", json={"title": "Hidden"}).status_code == 401


def test_user_cannot_read_update_or_delete_another_users_task(client):
    register(client, email="alex@example.com")
    register(client, email="blair@example.com", full_name="Blair Chen")
    owner = login(client, email="alex@example.com")
    other = login(client, email="blair@example.com")
    created = _create(client, owner)
    task_id = created.json()["id"]

    assert client.get(f"/api/tasks/{task_id}", headers=bearer(other)).status_code == 404
    assert (
        client.patch(
            f"/api/tasks/{task_id}",
            json={"title": "Taken"},
            headers=bearer(other),
        ).status_code
        == 404
    )
    assert client.delete(f"/api/tasks/{task_id}", headers=bearer(other)).status_code == 404

    owner_list = client.get("/api/tasks", headers=bearer(owner)).json()
    other_list = client.get("/api/tasks", headers=bearer(other)).json()
    assert owner_list["total"] == 1
    assert other_list["total"] == 0
    assert client.get(f"/api/tasks/{task_id}", headers=bearer(owner)).status_code == 200


def test_owner_can_update_and_delete(client):
    register(client)
    token = login(client)
    task_id = _create(client, token).json()["id"]
    updated = client.patch(
        f"/api/tasks/{task_id}",
        json={"status": "completed", "priority": "low"},
        headers=bearer(token),
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"
    assert updated.json()["priority"] == "low"

    deleted = client.delete(f"/api/tasks/{task_id}", headers=bearer(token))
    assert deleted.status_code == 204
    assert client.get(f"/api/tasks/{task_id}", headers=bearer(token)).status_code == 404


def test_filters_and_pagination_limits(client):
    register(client)
    token = login(client)
    _create(client, token, title="Alpha notes", status="todo", priority="low")
    _create(client, token, title="Beta notes", status="completed", priority="high")
    filtered = client.get(
        "/api/tasks",
        params={"q": "alpha", "status": "todo", "priority": "low"},
        headers=bearer(token),
    )
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["title"] == "Alpha notes"
    rejected = client.get("/api/tasks", params={"page_size": 51}, headers=bearer(token))
    assert rejected.status_code == 422


def test_summary_counts_each_status(client):
    register(client)
    token = login(client, password=PASSWORD)
    _create(client, token, title="One", status="todo", priority="medium")
    _create(client, token, title="Two", status="todo", priority="medium")
    _create(client, token, title="Three", status="completed", priority="medium")
    summary = client.get("/api/tasks/summary", headers=bearer(token)).json()
    assert summary == {"total": 3, "todo": 2, "in_progress": 0, "completed": 1}
