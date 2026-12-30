"""Feature: get a price (quote) and buy a policy.

The premium is the price of the policy for one year:
    coverage x product rate, then an extra charge that depends on age.

    Product   Rate        Age        Extra
    Motor     3%          18 to 25   +50%
    Travel    5%          26 to 59   none
    Home      1%          60 to 75   +20%
"""
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.db import get_db
from app.api.models import Policy, User
from app.api.security import current_user, require_role
from app.api.settings import PLANTED_BUGS

router = APIRouter(tags=["policies"])

RATE_PERCENT = {"Motor": 3, "Travel": 5, "Home": 1}


class QuoteIn(BaseModel):
    product: Literal["Motor", "Travel", "Home"]
    age: int = Field(ge=18, le=75, strict=True)
    coverage_limit: int = Field(ge=1000, le=50000, multiple_of=1000, strict=True)


def calculate_premium(product: str, age: int, coverage_limit: int) -> int:
    senior_age = 61 if PLANTED_BUGS else 60  # BUG when switched on: age 60 pays too little
    if age <= 25:
        extra_percent = 50
    elif age >= senior_age:
        extra_percent = 20
    else:
        extra_percent = 0
    # Whole numbers only. Coverage is a multiple of 1000, so nothing is lost by the division.
    return coverage_limit * RATE_PERCENT[product] * (100 + extra_percent) // 10000


def policy_dict(policy: Policy) -> dict:
    return {
        "id": policy.id,
        "product": policy.product,
        "coverage_limit": policy.coverage_limit,
        "status": policy.status,
        "annual_premium": policy.annual_premium,
    }


@router.post("/quotes")
def get_quote(body: QuoteIn, user: User = Depends(current_user)):
    """Only calculates. Nothing is saved, so the answer is 200 and not 201."""
    premium = calculate_premium(body.product, body.age, body.coverage_limit)
    return {**body.model_dump(), "annual_premium": premium}


@router.post("/policies", status_code=201)
def buy_policy(
    body: QuoteIn,
    user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    policy = Policy(
        owner_id=user.id,
        product=body.product,
        coverage_limit=body.coverage_limit,
        status="ACTIVE",
        # The server works out the price again. It never trusts a price sent by the browser.
        annual_premium=calculate_premium(body.product, body.age, body.coverage_limit),
    )
    db.add(policy)
    db.commit()
    return policy_dict(policy)


@router.get("/policies")
def list_policies(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(Policy).order_by(Policy.id)
    if user.role == "customer":
        query = query.where(Policy.owner_id == user.id)
    return [policy_dict(policy) for policy in db.scalars(query)]
