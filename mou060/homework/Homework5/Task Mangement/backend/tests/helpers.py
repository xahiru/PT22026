"""Shared API helpers."""

PASSWORD = "ExamplePassword123"


def register(client, email="alex@example.com", full_name="Alex Morgan", password=PASSWORD):
    return client.post(
        "/api/auth/register",
        json={"full_name": full_name, "email": email, "password": password},
    )


def login(client, email="alex@example.com", password=PASSWORD):
    response = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
