"""Booking business logic: booking tickets, adding seats and cancelling."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app import clock
from app.errors import BusinessRuleError, ForbiddenError, NotFoundError
from app.models import Booking, Event, User
from app.services.event_service import EventService

CONFIRMED = "confirmed"
CANCELLED = "cancelled"


class BookingService:
    def __init__(self, db: Session):
        self.db = db
        self.events = EventService(db)

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        event = self.events.get(event_id)
        if event.date_time <= clock.now():
            raise BusinessRuleError("This event has already started, so it can no longer be booked.")
        if tickets > event.seats_available:
            raise BusinessRuleError(
                f"Only {event.seats_available} seats are available, so {tickets} tickets cannot be booked."
            )

        # Decrement atomically so two simultaneous bookings can never oversell.
        result = self.db.execute(
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
        )
        if result.rowcount != 1:
            self.db.rollback()
            raise BusinessRuleError("Those seats were just taken. Please try a smaller number.")

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=round(event.ticket_price * tickets, 2),
            booked_at=clock.now(),
            status=CONFIRMED,
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(event)
        return booking

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.events.get(event_id)
        event.seats_available += seats
        self.db.commit()
        return event

    def for_user(self, user: User) -> list[Booking]:
        query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc(), Booking.id.desc())
        return list(self.db.scalars(query))

    def cancel(self, user: User, booking_id: int) -> Booking:
        booking = self.db.get(Booking, booking_id)
        if booking is None:
            raise NotFoundError(f"Booking {booking_id} was not found.")
        if booking.user_id != user.id:
            raise ForbiddenError("You can only cancel your own bookings.")
        if booking.status == CANCELLED:
            raise BusinessRuleError("This booking is already cancelled.")
        if booking.event.date_time <= clock.now():
            raise BusinessRuleError("This event has already started, so the booking can no longer be cancelled.")

        booking.status = CANCELLED
        booking.event.seats_available += booking.tickets
        self.db.commit()
        return booking
