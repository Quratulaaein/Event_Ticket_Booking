"""Unit tests for password hashing and tokens."""
from app.security import create_access_token, decode_access_token, hash_password, verify_password

SECRET = "unit-test-secret-that-is-long-enough-for-hs256"


def test_password_hash_round_trip():
    stored = hash_password("s3cret-pass")

    assert stored != "s3cret-pass"
    assert verify_password("s3cret-pass", stored)
    assert not verify_password("wrong", stored)


def test_same_password_gets_a_different_salt_each_time():
    assert hash_password("same") != hash_password("same")


def test_malformed_hash_never_verifies():
    assert not verify_password("anything", "not-a-real-hash")


def test_token_round_trip_and_tampering():
    token = create_access_token(42, SECRET, "HS256", expires_minutes=5)

    assert decode_access_token(token, SECRET, "HS256") == 42
    assert decode_access_token(token, "another-secret-that-is-long-enough-too", "HS256") is None


def test_expired_token_is_rejected():
    token = create_access_token(42, SECRET, "HS256", expires_minutes=-1)

    assert decode_access_token(token, SECRET, "HS256") is None
