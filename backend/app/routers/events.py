"""Event endpoints. Reading needs a logged-in user; changing needs an admin."""
from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db, require_admin
from app.models import Event, User
from app.schemas import EventCreate, EventOut, EventSearch, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


def get_event_service(db: Session = Depends(get_db)) -> EventService:
    return EventService(db)


@router.get("", response_model=list[EventOut])
def list_events(
    _: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
) -> list[Event]:
    return service.upcoming()


@router.get("/search", response_model=list[EventOut])
def search_events(
    filters: EventSearch = Depends(),
    _: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
) -> list[Event]:
    return service.search(filters)


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreate,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
) -> Event:
    return service.create(payload)


@router.put("/{event_id}", response_model=EventOut)
def update_event(
    event_id: int,
    payload: EventUpdate,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
) -> Event:
    return service.update(event_id, payload)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    _: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
) -> Response:
    service.delete(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
