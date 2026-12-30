"""Feature: totals for the top of the page. Customers see their own totals, adjusters see all."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.db import get_db
from app.api.models import Claim, Payment, Policy, User
from app.api.security import current_user
from app.api.settings import PLANTED_BUGS

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard")
def get_dashboard(user: User = Depends(current_user), db: Session = Depends(get_db)):
    claims = select(Claim.status, Claim.amount)
    payments = select(Payment.amount).join(Claim, Claim.id == Payment.claim_id)
    if user.role == "customer":
        claims = claims.join(Policy, Policy.id == Claim.policy_id).where(
            Policy.owner_id == user.id
        )
        payments = payments.join(Policy, Policy.id == Claim.policy_id).where(
            Policy.owner_id == user.id
        )
    rows = db.execute(claims).all()

    # BUG when switched on: pending claims are counted as approved money
    approved_statuses = ["APPROVED", "PENDING"] if PLANTED_BUGS else ["APPROVED"]
    return {
        "total_claims": len(rows),
        "pending_claims": len([row for row in rows if row.status == "PENDING"]),
        "approved_amount": sum(row.amount for row in rows if row.status in approved_statuses),
        "paid_amount": sum(db.scalars(payments)),
    }
