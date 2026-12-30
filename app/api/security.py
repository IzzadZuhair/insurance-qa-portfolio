"""Who are you, and what may you do? Shared by every file that has endpoints.

Three questions, always in this order:
  1. Do we know you?            no -> 401  (current_user)
  2. May your role do this?     no -> 403  (require_role)
  3. Is this record yours?      no -> 404  (find_claim_for)
"""
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.api.db import get_db
from app.api.models import Claim, Policy, User

# token -> user id. Kept in memory, so everyone is logged out when the server restarts.
TOKENS: dict[str, int] = {}


def token_from(authorization: str | None) -> str:
    """Take the token out of the header 'Authorization: Bearer <token>'."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    return authorization.removeprefix("Bearer ").strip()


def current_user(
    authorization: str | None = Header(default=None), db: Session = Depends(get_db)
) -> User:
    user_id = TOKENS.get(token_from(authorization))
    user = db.get(User, user_id) if user_id else None
    if user is None:
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    return user


def require_role(role: str):
    def checker(user: User = Depends(current_user)) -> User:
        if user.role != role:
            raise HTTPException(status_code=403, detail=f"{role} role required")
        return user

    return checker


def find_claim_for(user: User, claim_id: int, db: Session) -> Claim:
    """Return the claim if this user may see it. Adjusters see all; customers see their own.

    Someone else's claim gives 404, not 403: a 403 would confirm that the claim exists.
    """
    claim = db.get(Claim, claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    if user.role == "customer" and db.get(Policy, claim.policy_id).owner_id != user.id:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim
