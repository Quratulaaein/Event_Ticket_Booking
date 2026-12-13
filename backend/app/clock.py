"""A single place to ask for "now", so time rules are easy to reason about.

Event times are stored as naive local datetimes (what the admin typed), so we
compare against naive local now.
"""
from datetime import datetime


def now() -> datetime:
    return datetime.now()
