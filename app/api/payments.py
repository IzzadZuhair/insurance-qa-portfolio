"""Feature: pay an approved claim. Real money leaves the company here, so the risk is high.

Rules: only an adjuster, only an APPROVED claim, only once, and always the claim amount.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.db import get_db
from app.api.history import add_event
from app.api.models import Payment, User
from app.api.security import current_user, find_claim_for, require_role

router = APIRouter(tags=["payments"])


def payment_dict(payment: Payment) -> dict:
    return {
        "id": payment.id,
        "claim_id": payment.claim_id,
        "amount": payment.amount,
        "paid_by": payment.paid_by,
        "paid_at": payment.paid_at.isoformat(),
    }


@router.post("/claims/{claim_id}/payment", status_code=201)
def pay_claim(
    claim_id: int,
    user: User = Depends(require_role("adjuster")),
    db: Session = Depends(get_db),
):
    claim = find_claim_for(user, claim_id, db)
    if claim.status != "APPROVED":
        raise HTTPException(status_code=409, detail="Only an approved claim can be paid")

    # The client sends no amount: the server takes it from the claim.
    payment = Payment(claim_id=claim.id, amount=claim.amount, paid_by=user.id)
    db.add(payment)
    add_event(db, claim.id, "PAID", user.id)
    try:
        db.commit()
    except IntegrityError:
        # The database allows one payment per claim, even when two requests arrive together.
        db.rollback()
        raise HTTPException(status_code=409, detail="Claim was already paid")
    return payment_dict(payment)


@router.get("/claims/{claim_id}/payment")
def get_payment(
    claim_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    find_claim_for(user, claim_id, db)
    payment = db.scalar(select(Payment).where(Payment.claim_id == claim_id))
    if payment is None:
        raise HTTPException(status_code=404, detail="Claim has not been paid")
    return payment_dict(payment)
