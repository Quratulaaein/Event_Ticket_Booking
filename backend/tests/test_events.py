"""Admin event management and the upcoming events list."""
from tests.helpers import admin_headers, create_event, event_payload, past, user_headers


def test_admin_can_create_an_event(client):
    response = client.post("/api/events", json=event_payload(), headers=admin_headers(client))

    assert response.status_code == 201
    event = response.json()
    assert event["id"]
    assert event["event_code"] == "EVT-001"
    assert event["category"] == "concert"
    assert event["seats_available"] == 100
    assert event["ticket_price"] == 1500.0


def test_non_admin_cannot_create_update_or_delete_events(client):
    event = create_event(client)
    headers = user_headers(client)

    assert client.post("/api/events", json=event_payload(event_code="X-2"), headers=headers).status_code == 403
    assert client.put(f"/api/events/{event['id']}", json={"name": "Hacked"}, headers=headers).status_code == 403
    assert client.delete(f"/api/events/{event['id']}", headers=headers).status_code == 403


def test_event_code_must_be_unique_on_create(client):
    headers = admin_headers(client)
    create_event(client, headers=headers, event_code="EVT-001")

    response = client.post("/api/events", json=event_payload(event_code="EVT-001"), headers=headers)

    assert response.status_code == 409
    assert "EVT-001" in response.json()["detail"]


def test_event_code_must_be_unique_on_update(client):
    headers = admin_headers(client)
    create_event(client, headers=headers, event_code="EVT-001")
    second = create_event(client, headers=headers, event_code="EVT-002")

    response = client.put(f"/api/events/{second['id']}", json={"event_code": "EVT-001"}, headers=headers)

    assert response.status_code == 409


def test_event_validation_rejects_bad_values(client):
    headers = admin_headers(client)

    assert client.post("/api/events", json=event_payload(category="party"), headers=headers).status_code == 422
    assert client.post("/api/events", json=event_payload(ticket_price=-5), headers=headers).status_code == 422
    assert client.post("/api/events", json=event_payload(seats_available=-1), headers=headers).status_code == 422
    assert client.post("/api/events", json=event_payload(name=""), headers=headers).status_code == 422


def test_admin_can_update_an_event(client):
    headers = admin_headers(client)
    event = create_event(client, headers=headers)

    response = client.put(
        f"/api/events/{event['id']}",
        json={"name": "Arijit Singh Live – Encore", "ticket_price": 1800},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Arijit Singh Live – Encore"
    assert response.json()["ticket_price"] == 1800
    assert response.json()["venue"] == event["venue"]


def test_updating_or_deleting_a_missing_event_returns_404(client):
    headers = admin_headers(client)

    assert client.put("/api/events/999", json={"name": "Ghost"}, headers=headers).status_code == 404
    assert client.delete("/api/events/999", headers=headers).status_code == 404


def test_admin_can_delete_an_event(client):
    headers = admin_headers(client)
    event = create_event(client, headers=headers)

    response = client.delete(f"/api/events/{event['id']}", headers=headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=headers).json() == []


def test_list_shows_only_upcoming_events_sorted_by_date(client):
    headers = admin_headers(client)
    create_event(client, headers=headers, event_code="LATER", date_time=event_payload()["date_time"])
    create_event(client, headers=headers, event_code="PAST", date_time=past())
    from tests.helpers import future
    create_event(client, headers=headers, event_code="SOON", date_time=future(days=2))

    codes = [e["event_code"] for e in client.get("/api/events", headers=user_headers(client)).json()]

    assert codes == ["SOON", "LATER"]
