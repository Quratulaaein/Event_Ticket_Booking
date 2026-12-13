"""Booking tickets, adding seats and viewing my bookings."""
import pytest

from tests.helpers import admin_headers, create_event, past, user_headers


@pytest.fixture
def event(client):
    return create_event(client, seats_available=10, ticket_price=499.5)


def book(client, event_id, tickets, headers):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def seats_left(client, event_id, headers):
    events = client.get("/api/events/search", headers=headers).json()
    return next(e["seats_available"] for e in events if e["id"] == event_id)


def test_booking_reduces_seats_and_records_the_booking(client, event):
    headers = user_headers(client)

    response = book(client, event["id"], 3, headers)

    assert response.status_code == 201
    booking = response.json()
    assert booking["tickets"] == 3
    assert booking["total_price"] == pytest.approx(1498.5)
    assert booking["status"] == "confirmed"
    assert booking["booked_at"]
    assert booking["event"]["id"] == event["id"]
    assert seats_left(client, event["id"], headers) == 7


def test_booking_can_take_the_last_seats(client, event):
    headers = user_headers(client)

    assert book(client, event["id"], 10, headers).status_code == 201
    assert seats_left(client, event["id"], headers) == 0


@pytest.mark.parametrize("tickets", [0, -2, 1.5, "2", None, True])
def test_invalid_ticket_counts_are_rejected_and_seats_do_not_change(client, event, tickets):
    headers = user_headers(client)

    response = book(client, event["id"], tickets, headers)

    assert response.status_code == 422
    assert seats_left(client, event["id"], headers) == 10


def test_booking_more_tickets_than_available_is_rejected(client, event):
    headers = user_headers(client)

    response = book(client, event["id"], 11, headers)

    assert response.status_code == 400
    assert "10 seats" in response.json()["detail"]
    assert seats_left(client, event["id"], headers) == 10


def test_past_events_cannot_be_booked(client):
    admin = admin_headers(client)
    old = create_event(client, headers=admin, event_code="OLD", date_time=past())

    response = book(client, old["id"], 1, user_headers(client))

    assert response.status_code == 400
    assert "already started" in response.json()["detail"]


def test_booking_a_missing_event_returns_404(client):
    assert book(client, 999, 1, user_headers(client)).status_code == 404


def test_booking_price_is_fixed_at_time_of_booking(client, event):
    admin = admin_headers(client)
    headers = user_headers(client)
    book(client, event["id"], 2, headers)

    client.put(f"/api/events/{event['id']}", json={"ticket_price": 9999}, headers=admin)

    bookings = client.get("/api/bookings/me", headers=headers).json()
    assert bookings[0]["total_price"] == pytest.approx(999.0)


def test_admin_can_add_seats(client, event):
    admin = admin_headers(client)

    response = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=admin)

    assert response.status_code == 200
    assert response.json()["seats_available"] == 60


def test_only_admins_can_add_seats(client, event):
    response = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 5}, headers=user_headers(client))

    assert response.status_code == 403


@pytest.mark.parametrize("seats", [0, -5, 2.5])
def test_add_seats_rejects_invalid_amounts(client, event, seats):
    admin = admin_headers(client)

    response = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": seats}, headers=admin)

    assert response.status_code == 422


def test_my_bookings_lists_only_my_bookings_newest_first(client):
    admin = admin_headers(client)
    first = create_event(client, headers=admin, event_code="A")
    second = create_event(client, headers=admin, event_code="B")
    me = user_headers(client, email="me@example.com")
    someone_else = user_headers(client, email="other@example.com")
    book(client, first["id"], 1, me)
    book(client, second["id"], 2, me)
    book(client, first["id"], 4, someone_else)

    bookings = client.get("/api/bookings/me", headers=me).json()

    assert [b["event"]["event_code"] for b in bookings] == ["B", "A"]
    assert [b["tickets"] for b in bookings] == [2, 1]
