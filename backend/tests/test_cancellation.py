"""Cancelling bookings."""
from datetime import datetime, timedelta

from tests.helpers import admin_headers, create_event, user_headers


def book(client, event_id, tickets, headers):
    response = client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def cancel(client, booking_id, headers):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def test_cancelling_marks_booking_cancelled_and_returns_seats(client):
    event = create_event(client, seats_available=10)
    headers = user_headers(client)
    booking = book(client, event["id"], 4, headers)

    response = cancel(client, booking["id"], headers)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["event"]["seats_available"] == 10


def test_a_booking_cannot_be_cancelled_twice(client):
    event = create_event(client, seats_available=10)
    headers = user_headers(client)
    booking = book(client, event["id"], 4, headers)
    cancel(client, booking["id"], headers)

    response = cancel(client, booking["id"], headers)

    assert response.status_code == 400
    assert "already cancelled" in response.json()["detail"]
    events = client.get("/api/events", headers=headers).json()
    assert events[0]["seats_available"] == 10


def test_only_the_user_who_booked_can_cancel(client):
    event = create_event(client)
    owner = user_headers(client, email="owner@example.com")
    stranger = user_headers(client, email="stranger@example.com")
    booking = book(client, event["id"], 1, owner)

    assert cancel(client, booking["id"], stranger).status_code == 403
    assert cancel(client, booking["id"], admin_headers(client)).status_code == 403


def test_cannot_cancel_after_the_event_has_started(client):
    admin = admin_headers(client)
    soon = (datetime.now() + timedelta(seconds=2)).replace(microsecond=0).isoformat()
    event = create_event(client, headers=admin, date_time=soon)
    headers = user_headers(client)
    booking = book(client, event["id"], 1, headers)

    # The admin moves the event into the past, as if it had already started.
    started = (datetime.now() - timedelta(hours=1)).replace(microsecond=0).isoformat()
    client.put(f"/api/events/{event['id']}", json={"date_time": started}, headers=admin)

    response = cancel(client, booking["id"], headers)

    assert response.status_code == 400
    assert "already started" in response.json()["detail"]


def test_cancelling_a_missing_booking_returns_404(client):
    assert cancel(client, 999, user_headers(client)).status_code == 404
