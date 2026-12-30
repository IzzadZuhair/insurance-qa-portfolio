"""Feature: notes on a claim. The customer who owns it and any adjuster can read and write them."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.db import get_db
from app.api.models import ClaimNote, User
from app.api.security import current_user, find_claim_for
from app.api.settings import PLANTED_BUGS

router = APIRouter(tags=["notes"])


class NoteIn(BaseModel):
    text: str = Field(min_length=1, max_length=500)


def note_dict(note: ClaimNote, username: str) -> dict:
    return {
        "id": note.id,
        "text": note.text,
        "by": username,
        "at": note.created_at.isoformat(),
    }


@router.post("/claims/{claim_id}/notes", status_code=201)
def add_note(
    claim_id: int,
    body: NoteIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    find_claim_for(user, claim_id, db)
    if not body.text.strip():
        raise HTTPException(status_code=422, detail="Note must not be blank")
    note = ClaimNote(claim_id=claim_id, author_id=user.id, text=body.text.strip())
    db.add(note)
    db.commit()
    return note_dict(note, user.username)


@router.get("/claims/{claim_id}/notes")
def list_notes(
    claim_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    if not PLANTED_BUGS:  # BUG when switched on: nobody checks whose claim this is
        find_claim_for(user, claim_id, db)
    rows = db.execute(
        select(ClaimNote, User.username)
        .join(User, User.id == ClaimNote.author_id)
        .where(ClaimNote.claim_id == claim_id)
        .order_by(ClaimNote.id)  # oldest first
    )
    return [note_dict(note, username) for note, username in rows]
