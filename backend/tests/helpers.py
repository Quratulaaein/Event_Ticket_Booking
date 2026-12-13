"""Small helpers that keep tests readable."""
from datetime import datetime, timedelta

ADMIN_EMAIL = "admin@example.com"
PASSWORD = "secret123"


def register(client, email="user@example.com", name="Test User", password=PASSWORD):
    return client.post("/api/auth/register", json={"name": name, "email": email, "password": password})


def login_token(client, email="user@example.com", password=PASSWORD) -> str:
    register(client, email=email)
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    return response.json()["access_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def user_headers(client, email="user@example.com") -> dict:
    return auth_header(login_token(client, email=email))


def admin_headers(client) -> dict:
    return auth_header(login_token(client, email=ADMIN_EMAIL))


def future(days=10) -> str:
    return (datetime.now() + timedelta(days=days)).replace(microsecond=0).isoformat()


def past(days=1) -> str:
    return (datetime.now() - timedelta(days=days)).replace(microsecond=0).isoformat()


def event_payload(**overrides) -> dict:
    payload = {
        "event_code": "EVT-001",
        "name": "Arijit Singh Live",
        "venue": "JLN Stadium, Delhi",
        "category": "concert",
        "date_time": future(),
        "ticket_price": 1500.0,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def create_event(client, headers=None, **overrides) -> dict:
    headers = headers or admin_headers(client)
    response = client.post("/api/events", json=event_payload(**overrides), headers=headers)
    assert response.status_code == 201, response.text
    return response.json()
