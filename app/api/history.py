"""Feature: claim history (an audit trail). Who did what to this claim, and when?"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.db import get_db
from app.api.models import ClaimEvent, User
from app.api.security import current_user, find_claim_for

router = APIRouter(tags=["history"])


def add_event(db: Session, claim_id: int, event: str, user_id: int) -> None:
    """Add one line to the history.

    There is no commit here on purpose. The caller commits, so the change and its history line
    are saved together or not at all.
    """
    db.add(ClaimEvent(claim_id=claim_id, event=event, user_id=user_id))


@router.get("/claims/{claim_id}/history")
def get_history(
    claim_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    find_claim_for(user, claim_id, db)
    rows = db.execute(
        select(ClaimEvent, User.username)
        .join(User, User.id == ClaimEvent.user_id)
        .where(ClaimEvent.claim_id == claim_id)
        .order_by(ClaimEvent.id)  # oldest first
    )
    return [
        {"event": event.event, "by": username, "at": event.created_at.isoformat()}
        for event, username in rows
    ]
