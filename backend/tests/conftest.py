"""Shared pytest fixtures.

Every test gets a brand new SQLite file database inside pytest's tmp_path,
so tests never share state and never touch the real app.db.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import create_app

ADMIN_EMAIL = "admin@example.com"


@pytest.fixture
def client(tmp_path):
    app = create_app(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        admin_emails={ADMIN_EMAIL},
        jwt_secret="test-secret-that-is-long-enough-for-hs256",
    )
    with TestClient(app) as test_client:
        yield test_client
