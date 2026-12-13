"""Application settings, read from environment variables with safe defaults."""
import os
from dataclasses import dataclass, field


def _split_emails(raw: str) -> set[str]:
    return {email.strip().lower() for email in raw.split(",") if email.strip()}


@dataclass(frozen=True)
class Settings:
    database_url: str = "sqlite:///./app.db"
    jwt_secret: str = "dev-only-secret-change-me-in-production-please"
    jwt_algorithm: str = "HS256"
    token_expiry_minutes: int = 60 * 24
    admin_emails: frozenset[str] = field(default_factory=frozenset)

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_url=os.getenv("DATABASE_URL", cls.database_url),
            jwt_secret=os.getenv("JWT_SECRET", cls.jwt_secret),
            admin_emails=frozenset(_split_emails(os.getenv("ADMIN_EMAILS", "admin@example.com"))),
        )
