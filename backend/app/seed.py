"""Create a demo admin, a demo user and sample upcoming events.

Run from the backend folder:  python -m app.seed
"""
from datetime import datetime, timedelta

from sqlalchemy import select

from app.config import Settings
from app.database import Base, build_session_factory
from app import models  # noqa: F401
from app.models import Event, User
from app.security import hash_password

SAMPLE_EVENTS = [
    ("CON-ARJ-01", "Arijit Singh Live in Concert", "JLN Stadium, Delhi", "concert", 6, 1999, 250),
    ("CNF-AI-26", "India AI Summit 2026", "Bangalore International Exhibition Centre", "conference", 12, 2499, 400),
    ("SPT-ISL-07", "ISL: Mumbai City vs Kerala Blasters", "Mumbai Football Arena", "sports", 9, 499, 800),
    ("THR-HAM-03", "Hamlet – Prithvi Players", "Prithvi Theatre, Mumbai", "theatre", 4, 650, 120),
    ("COM-ZAK-11", "Zakir Khan: Papa Yaar", "Siri Fort Auditorium, Delhi", "comedy", 18, 999, 3),
    ("WRK-REA-02", "Hands-on React Workshop", "91springboard, Noida", "workshop", 2, 0, 40),
    ("SPT-IPL-FIN", "IPL Final Screening", "PVR Select City Walk, Delhi", "sports", 15, 350, 0),  # sold out
]


def seed(settings: Settings) -> None:
    session_factory = build_session_factory(settings.database_url)
    Base.metadata.create_all(bind=session_factory.kw["bind"])
    with session_factory() as db:
        for name, email, is_admin in [("Admin", "admin@example.com", True), ("Demo User", "user@example.com", False)]:
            if not db.scalar(select(User).where(User.email == email)):
                db.add(User(name=name, email=email, password_hash=hash_password("password123"), is_admin=is_admin))
        now = datetime.now().replace(second=0, microsecond=0)
        for code, name, venue, category, days, price, seats in SAMPLE_EVENTS:
            if not db.scalar(select(Event).where(Event.event_code == code)):
                db.add(Event(event_code=code, name=name, venue=venue, category=category,
                             date_time=(now + timedelta(days=days)).replace(hour=19, minute=0),
                             ticket_price=price, seats_available=seats))
        db.commit()
    print("Seeded. Log in as admin@example.com / password123 or user@example.com / password123")


if __name__ == "__main__":
    seed(Settings.from_env())
