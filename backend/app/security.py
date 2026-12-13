"""Password hashing and JWT helpers.

Passwords are hashed with PBKDF2-HMAC-SHA256 from the standard library, with a
random per-user salt, so no native crypto dependency is needed.
"""
import base64
import os
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

PBKDF2_ITERATIONS = int(os.getenv("PBKDF2_ITERATIONS", "200000"))


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    # The iteration count is stored with the hash so it can be raised later
    # without breaking existing passwords.
    return f"{PBKDF2_ITERATIONS}${base64.b64encode(salt).decode()}${base64.b64encode(digest).decode()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        iterations, salt_b64, digest_b64 = stored_hash.split("$", 2)
        iterations_count = int(iterations)
    except ValueError:
        return False
    salt = base64.b64decode(salt_b64)
    expected = base64.b64decode(digest_b64)
    actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations_count)
    return hmac.compare_digest(actual, expected)


def create_access_token(user_id: int, secret: str, algorithm: str, expires_minutes: int) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    return jwt.encode({"sub": str(user_id), "exp": expires_at}, secret, algorithm=algorithm)


def decode_access_token(token: str, secret: str, algorithm: str) -> int | None:
    """Return the user id inside a valid token, or None if the token is invalid or expired."""
    try:
        payload = jwt.decode(token, secret, algorithms=[algorithm])
        return int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None
