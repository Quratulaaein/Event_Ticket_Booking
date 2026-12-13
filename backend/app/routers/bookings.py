"""Booking endpoints."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db, require_admin
from app.models import Booking, Event, User
from app.schemas import AddSeatsRequest, BookingOut, BookingRequest, EventOut
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api", tags=["bookings"])


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(db)


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def book_tickets(
    event_id: int,
    payload: BookingRequest,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
) -> Booking:
    return service.book(user, event_id, payload.tickets)


@router.post("/events/{event_id}/add-seats", response_model=EventOut)
def add_seats(
    event_id: int,
    payload: AddSeatsRequest,
    _: User = Depends(require_admin),
    service: BookingService = Depends(get_booking_service),
) -> Event:
    return service.add_seats(event_id, payload.seats)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
) -> list[Booking]:
    return service.for_user(user)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
) -> Booking:
    return service.cancel(user, booking_id)
