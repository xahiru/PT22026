"""Authentication and account rules."""

from sqlalchemy import func, select

from app.db.seed import seed_admin
from app.models.enums import UserRole
from app.models.user import User
from tests.helpers import PASSWORD, bearer, login, register


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready(client):
    response = client.get("/api/health/ready")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"


def test_register_success(client):
    response = register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alex@example.com"
    assert body["role"] == "user"
    assert body["full_name"] == "Alex Morgan"
    assert "password" not in body
    assert "password_hash" not in body


def test_register_duplicate_email(client):
    assert register(client).status_code == 201
    again = register(client, email="Alex@Example.com")
    assert again.status_code == 400
    assert again.json()["detail"] == "An account with this email already exists."


def test_register_rejects_admin_role(client):
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": "Alex Morgan",
            "email": "alex@example.com",
            "password": PASSWORD,
            "role": "admin",
        },
    )
    assert response.status_code == 422


def test_login_success_and_me(client):
    register(client)
    response = client.post(
        "/api/auth/login",
        json={"email": "alex@example.com", "password": PASSWORD},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["role"] == "user"
    me = client.get("/api/auth/me", headers=bearer(body["access_token"]))
    assert me.status_code == 200
    assert me.json()["email"] == "alex@example.com"


def test_login_failure_does_not_reveal_which_part_failed(client):
    register(client)
    unknown = client.post(
        "/api/auth/login",
        json={"email": "missing@example.com", "password": PASSWORD},
    )
    wrong = client.post(
        "/api/auth/login",
        json={"email": "alex@example.com", "password": "wrong-password-1"},
    )
    assert unknown.status_code == 401
    assert wrong.status_code == 401
    assert unknown.json()["detail"] == wrong.json()["detail"]


def test_password_is_stored_as_a_hash(client, db):
    register(client)
    user = db.scalar(select(User).where(User.email == "alex@example.com"))
    db.refresh(user)
    assert user.password_hash != PASSWORD
    assert user.password_hash.startswith("$argon2")


def test_me_requires_authentication(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_deactivated_user_cannot_authenticate_or_call_me(client, db):
    register(client)
    token = login(client)
    user = db.scalar(select(User).where(User.email == "alex@example.com"))
    user.is_active = False
    db.commit()

    reused = client.get("/api/auth/me", headers=bearer(token))
    assert reused.status_code == 401

    login_again = client.post(
        "/api/auth/login",
        json={"email": "alex@example.com", "password": PASSWORD},
    )
    assert login_again.status_code == 401
    assert login_again.json()["detail"] == "Invalid email or password."


def test_profile_name_and_password_can_be_updated(client):
    register(client)
    token = login(client)
    headers = bearer(token)

    renamed = client.patch(
        "/api/auth/profile",
        json={"full_name": "Alex Rivera"},
        headers=headers,
    )
    assert renamed.status_code == 200
    assert renamed.json()["full_name"] == "Alex Rivera"
    assert "password_hash" not in renamed.json()

    rejected = client.post(
        "/api/auth/password",
        json={"current_password": "wrong-password-1", "new_password": "AnotherPass123"},
        headers=headers,
    )
    assert rejected.status_code == 400

    changed = client.post(
        "/api/auth/password",
        json={"current_password": PASSWORD, "new_password": "AnotherPass123"},
        headers=headers,
    )
    assert changed.status_code == 204

    old_login = client.post(
        "/api/auth/login",
        json={"email": "alex@example.com", "password": PASSWORD},
    )
    assert old_login.status_code == 401
    assert login(client, password="AnotherPass123")


def test_profile_requires_authentication(client):
    assert client.patch("/api/auth/profile", json={"full_name": "Alex Rivera"}).status_code == 401
    assert client.post(
        "/api/auth/password",
        json={"current_password": PASSWORD, "new_password": "AnotherPass123"},
    ).status_code == 401


def test_seed_admin_is_idempotent(db):
    assert seed_admin() == "created"
    assert seed_admin() == "skipped"
    count = db.scalar(
        select(func.count()).select_from(User).where(User.role == UserRole.ADMIN.value)
    )
    assert count == 1
    admin = db.scalar(select(User).where(User.role == UserRole.ADMIN.value))
    db.refresh(admin)
    assert admin.password_hash.startswith("$argon2")
    assert not admin.password_hash.endswith("change_this_admin_password")
