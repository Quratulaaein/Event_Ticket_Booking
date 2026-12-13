"""Event endpoints."""
from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.models import User

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("")
def list_events(_: User = Depends(get_current_user)) -> list:
    return []
