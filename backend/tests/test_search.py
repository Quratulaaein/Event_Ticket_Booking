"""Searching upcoming events by name, venue, category, date range and price range."""
import pytest

from tests.helpers import admin_headers, create_event, future, user_headers


@pytest.fixture
def catalogue(client):
    headers = admin_headers(client)
    create_event(client, headers=headers, event_code="C1", name="Arijit Singh Live", venue="JLN Stadium, Delhi",
                 category="concert", ticket_price=1500, date_time=future(5))
    create_event(client, headers=headers, event_code="T1", name="Hamlet", venue="Prithvi Theatre, Mumbai",
                 category="theatre", ticket_price=600, date_time=future(12))
    create_event(client, headers=headers, event_code="S1", name="IPL Final", venue="Wankhede Stadium, Mumbai",
                 category="sports", ticket_price=3000, date_time=future(30))
    return user_headers(client)


def codes(response):
    assert response.status_code == 200, response.text
    return sorted(e["event_code"] for e in response.json())


def test_search_by_name_is_case_insensitive_and_partial(client, catalogue):
    assert codes(client.get("/api/events/search", params={"name": "arijit"}, headers=catalogue)) == ["C1"]


def test_search_by_venue(client, catalogue):
    assert codes(client.get("/api/events/search", params={"venue": "mumbai"}, headers=catalogue)) == ["S1", "T1"]


def test_search_by_category(client, catalogue):
    assert codes(client.get("/api/events/search", params={"category": "sports"}, headers=catalogue)) == ["S1"]


def test_search_by_price_range(client, catalogue):
    params = {"min_price": 500, "max_price": 1500}
    assert codes(client.get("/api/events/search", params=params, headers=catalogue)) == ["C1", "T1"]


def test_search_by_date_range(client, catalogue):
    params = {"date_from": future(10), "date_to": future(20)}
    assert codes(client.get("/api/events/search", params=params, headers=catalogue)) == ["T1"]


def test_search_combines_filters(client, catalogue):
    params = {"venue": "mumbai", "max_price": 1000}
    assert codes(client.get("/api/events/search", params=params, headers=catalogue)) == ["T1"]


def test_search_with_no_filters_returns_all_upcoming(client, catalogue):
    assert codes(client.get("/api/events/search", headers=catalogue)) == ["C1", "S1", "T1"]


def test_search_rejects_an_inverted_price_range(client, catalogue):
    params = {"min_price": 2000, "max_price": 100}
    assert client.get("/api/events/search", params=params, headers=catalogue).status_code == 400
