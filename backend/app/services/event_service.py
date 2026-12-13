"""Event business logic, kept free of HTTP concerns."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import clock
from app.errors import BusinessRuleError, ConflictError, NotFoundError
from app.models import Event
from app.schemas import EventCreate, EventSearch, EventUpdate


class EventService:
    def __init__(self, db: Session):
        self.db = db

    def get(self, event_id: int) -> Event:
        event = self.db.get(Event, event_id)
        if event is None:
            raise NotFoundError(f"Event {event_id} was not found.")
        return event

    def create(self, data: EventCreate) -> Event:
        self._ensure_code_is_free(data.event_code)
        event = Event(**data.model_dump(mode="python") | {"category": data.category.value})
        self.db.add(event)
        self.db.commit()
        return event

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.get(event_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)
        if "event_code" in changes and changes["event_code"] != event.event_code:
            self._ensure_code_is_free(changes["event_code"])
        if "category" in changes:
            changes["category"] = changes["category"].value
        for field, value in changes.items():
            setattr(event, field, value)
        self.db.commit()
        return event

    def delete(self, event_id: int) -> None:
        self.db.delete(self.get(event_id))
        self.db.commit()

    def upcoming(self) -> list[Event]:
        return self.search(EventSearch())

    def search(self, filters: EventSearch) -> list[Event]:
        if filters.min_price is not None and filters.max_price is not None and filters.min_price > filters.max_price:
            raise BusinessRuleError("min_price cannot be greater than max_price.")
        if filters.date_from and filters.date_to and filters.date_from > filters.date_to:
            raise BusinessRuleError("date_from cannot be after date_to.")

        query = select(Event).where(Event.date_time >= clock.now())
        if filters.name:
            query = query.where(Event.name.ilike(f"%{filters.name.strip()}%"))
        if filters.venue:
            query = query.where(Event.venue.ilike(f"%{filters.venue.strip()}%"))
        if filters.category:
            query = query.where(Event.category == filters.category.value)
        if filters.date_from:
            query = query.where(Event.date_time >= filters.date_from)
        if filters.date_to:
            query = query.where(Event.date_time <= filters.date_to)
        if filters.min_price is not None:
            query = query.where(Event.ticket_price >= filters.min_price)
        if filters.max_price is not None:
            query = query.where(Event.ticket_price <= filters.max_price)
        return list(self.db.scalars(query.order_by(Event.date_time)))

    def _ensure_code_is_free(self, event_code: str) -> None:
        if self.db.scalar(select(Event).where(Event.event_code == event_code)):
            raise ConflictError(f"An event with code '{event_code}' already exists.")
