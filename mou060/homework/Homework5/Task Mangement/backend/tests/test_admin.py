"""Admin authorization."""

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User
from tests.helpers import PASSWORD, bearer, login, register


def _make_admin(email="root@example.com"):
    db = SessionLocal()
    admin = User(
        full_name="Root Admin",
        email=email,
        password_hash=hash_password(PASSWORD),
        role="admin",
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.close()


def test_regular_user_cannot_call_admin_endpoints(client):
    register(client)
    token = login(client)
    headers = bearer(token)
    assert client.get("/api/admin/summary", headers=headers).status_code == 403
    assert client.get("/api/admin/users", headers=headers).status_code == 403
    assert client.get("/api/admin/analytics", headers=headers).status_code == 403
    assert client.get("/api/admin/tasks", headers=headers).status_code == 404


def test_admin_endpoints_require_authentication(client):
    assert client.get("/api/admin/summary").status_code == 401


def test_admin_can_view_summary_users_and_analytics(client):
    register(client, email="alex@example.com")
    user_token = login(client, email="alex@example.com")
    client.post(
        "/api/tasks",
        json={"title": "Shared view", "status": "completed", "priority": "medium"},
        headers=bearer(user_token),
    )
    _make_admin()
    admin_token = login(client, email="root@example.com")
    headers = bearer(admin_token)

    summary = client.get("/api/admin/summary", headers=headers)
    assert summary.status_code == 200
    assert summary.json()["total_users"] == 2
    assert summary.json()["completed_tasks"] == 1

    users = client.get("/api/admin/users", params={"q": "alex"}, headers=headers)
    assert users.status_code == 200
    assert users.json()["total"] == 1
    assert "password_hash" not in users.json()["items"][0]

    analytics = client.get("/api/admin/analytics", headers=headers)
    assert analytics.status_code == 200
    body = analytics.json()
    assert body["total_tasks"] == 1
    assert body["completed_tasks"] == 1
    assert body["completion_rate"] == 100
    assert body["tasks_by_status"][2] == {"key": "completed", "count": 1}
    assert len(body["tasks_created"]) == 14
    assert "Shared view" not in analytics.text
    assert "alex@example.com" not in analytics.text
    assert client.get("/api/admin/tasks", headers=headers).status_code == 404


def test_admin_can_deactivate_another_user_but_not_self(client, db):
    register(client, email="alex@example.com")
    _make_admin()
    admin_token = login(client, email="root@example.com")
    headers = bearer(admin_token)
    admin = db.scalar(select(User).where(User.email == "root@example.com"))
    db.refresh(admin)
    user = db.scalar(select(User).where(User.email == "alex@example.com"))
    db.refresh(user)

    denied = client.patch(
        f"/api/admin/users/{admin.id}/status",
        json={"is_active": False},
        headers=headers,
    )
    assert denied.status_code == 400

    changed = client.patch(
        f"/api/admin/users/{user.id}/status",
        json={"is_active": False},
        headers=headers,
    )
    assert changed.status_code == 200
    assert changed.json()["is_active"] is False
    assert "password_hash" not in changed.json()

    blocked = client.post(
        "/api/auth/login",
        json={"email": "alex@example.com", "password": PASSWORD},
    )
    assert blocked.status_code == 401
