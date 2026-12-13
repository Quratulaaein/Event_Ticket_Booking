"""Registration, login and token protection."""
from tests.helpers import ADMIN_EMAIL, PASSWORD, auth_header, register


def test_register_creates_a_user_without_exposing_the_password(client):
    response = register(client, email="Asha@Example.com", name="Asha")

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "asha@example.com"
    assert body["name"] == "Asha"
    assert body["is_admin"] is False
    assert "password" not in body and "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    register(client, email="asha@example.com")

    response = register(client, email="ASHA@example.com")

    assert response.status_code == 409
    assert "already registered" in response.json()["detail"]


def test_register_rejects_short_password_and_bad_email(client):
    assert register(client, password="123").status_code == 422
    assert register(client, email="not-an-email").status_code == 422


def test_configured_admin_email_registers_as_admin(client):
    response = register(client, email=ADMIN_EMAIL)

    assert response.json()["is_admin"] is True


def test_login_returns_a_bearer_token(client):
    register(client, email="asha@example.com")

    response = client.post("/api/auth/login", json={"email": "asha@example.com", "password": PASSWORD})

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "asha@example.com"


def test_login_rejects_wrong_password_and_unknown_user(client):
    register(client, email="asha@example.com")

    wrong = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "nope-nope"})
    unknown = client.post("/api/auth/login", json={"email": "ghost@example.com", "password": PASSWORD})

    assert wrong.status_code == 401
    assert unknown.status_code == 401


def test_protected_endpoint_requires_a_valid_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/events", headers=auth_header("garbage")).status_code == 401
