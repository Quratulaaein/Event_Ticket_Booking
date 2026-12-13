"""Shared pytest fixtures.

Every test gets a brand new SQLite file database inside pytest's tmp_path,
so tests never share state and never touch the real app.db.
"""
import os

# Keep password hashing cheap in tests; production uses the strong default.
os.environ.setdefault("PBKDF2_ITERATIONS", "1000")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import create_app  # noqa: E402

from tests.helpers import ADMIN_EMAIL  # noqa: E402


@pytest.fixture
def client(tmp_path):
    app = create_app(
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        admin_emails={ADMIN_EMAIL},
        jwt_secret="test-secret-that-is-long-enough-for-hs256",
    )
    with TestClient(app) as test_client:
        yield test_client
