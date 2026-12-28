"""Insurance claims API used as the system under test.

Set PLANTED_BUGS=1 to switch on deliberate defects that the test suite is designed to catch:
  1. Claim amounts up to 1000 above the coverage limit are accepted.
  2. Approve/reject is not atomic, so two decisions on one claim can both succeed (a race condition).
"""
import hashlib
import json
import os
import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Response
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.db import SessionLocal, engine, get_db
from app.api.models import Base, Claim, IdempotencyRecord, Policy, User

PLANTED_BUGS = os.getenv("PLANTED_BUGS") == "1"
TOKENS: dict[str, int] = {}


def seed(db: Session) -> None:
    if db.scalar(select(User.id).limit(1)) is not None:
        return
    db.add_all(
        [
            User(id=1, username="customer1", password="pass123", role="customer"),
            User(id=2, username="customer2", password="pass123", role="customer"),
            User(id=3, username="adjuster1", password="pass123", role="adjuster"),
        ]
    )
    db.flush()
    db.add_all(
        [
            Policy(id=1, owner_id=1, product="Motor", coverage_limit=5000, status="ACTIVE"),
            Policy(id=2, owner_id=1, product="Travel", coverage_limit=3000, status="EXPIRED"),
            Policy(id=3, owner_id=2, product="Home", coverage_limit=10000, status="ACTIVE"),
        ]
    )
    db.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        try:
            seed(db)
        except IntegrityError:
            db.rollback()  # another worker seeded first
    yield


app = FastAPI(title="Insurance Claims API", lifespan=lifespan)


# ---------- schemas ----------
class LoginIn(BaseModel):
    username: str
    password: str


class ClaimIn(BaseModel):
    policy_id: int
    amount: int = Field(gt=0)
    reason: str = Field(min_length=1, max_length=200)


def claim_dict(claim: Claim) -> dict:
    return {
        "id": claim.id,
        "policy_id": claim.policy_id,
        "amount": claim.amount,
        "reason": claim.reason,
        "status": claim.status,
        "decided_by": claim.decided_by,
        "created_at": claim.created_at.isoformat() if claim.created_at else None,
    }


# ---------- auth ----------
def current_user(
    authorization: str | None = Header(default=None), db: Session = Depends(get_db)
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    user_id = TOKENS.get(authorization.removeprefix("Bearer ").strip())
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


@app.get("/health")
def health():
    return {"status": "ok", "planted_bugs": PLANTED_BUGS}


@app.post("/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == body.username))
    if user is None or user.password != body.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = secrets.token_hex(16)
    TOKENS[token] = user.id
    return {"token": token, "username": user.username, "role": user.role}


# ---------- policies ----------
@app.get("/policies")
def list_policies(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(Policy).order_by(Policy.id)
    if user.role == "customer":
        query = query.where(Policy.owner_id == user.id)
    return [
        {
            "id": p.id,
            "product": p.product,
            "coverage_limit": p.coverage_limit,
            "status": p.status,
        }
        for p in db.scalars(query)
    ]


# ---------- claims ----------
@app.post("/claims", status_code=201)
def create_claim(
    body: ClaimIn,
    response: Response,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    if not body.reason.strip():
        raise HTTPException(status_code=422, detail="Reason must not be blank")

    policy = db.get(Policy, body.policy_id)
    if policy is None or policy.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Policy not found")
    if policy.status != "ACTIVE":
        raise HTTPException(status_code=422, detail="Policy is not active")
    limit = policy.coverage_limit + (1000 if PLANTED_BUGS else 0)
    if body.amount > limit:
        raise HTTPException(status_code=422, detail="Amount exceeds the coverage limit")

    record = None
    if idempotency_key:
        request_hash = hashlib.sha256(
            json.dumps(body.model_dump(), sort_keys=True).encode()
        ).hexdigest()
        record = IdempotencyRecord(
            key=idempotency_key, user_id=user.id, request_hash=request_hash
        )
        db.add(record)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            existing = db.scalar(
                select(IdempotencyRecord).where(
                    IdempotencyRecord.key == idempotency_key,
                    IdempotencyRecord.user_id == user.id,
                )
            )
            if existing.request_hash != request_hash:
                raise HTTPException(
                    status_code=422,
                    detail="Idempotency-Key was already used with a different request",
                )
            if existing.response_body is None:
                raise HTTPException(
                    status_code=409, detail="A request with this key is still in progress"
                )
            return JSONResponse(
                status_code=200,
                content=json.loads(existing.response_body),
                headers={"Idempotent-Replay": "true"},
            )

    claim = Claim(policy_id=policy.id, amount=body.amount, reason=body.reason.strip())
    db.add(claim)
    db.flush()
    result = claim_dict(claim)
    if record is not None:
        record.status_code = 201
        record.response_body = json.dumps(result)
    db.commit()
    return result


@app.get("/claims")
def list_claims(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = select(Claim).order_by(Claim.id.desc())
    if user.role == "customer":
        query = query.join(Policy, Policy.id == Claim.policy_id).where(
            Policy.owner_id == user.id
        )
    return [claim_dict(c) for c in db.scalars(query)]


@app.get("/claims/{claim_id}")
def get_claim(claim_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    claim = db.get(Claim, claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")
    if user.role == "customer":
        policy = db.get(Policy, claim.policy_id)
        if policy.owner_id != user.id:
            raise HTTPException(status_code=404, detail="Claim not found")
    return claim_dict(claim)


def decide(claim_id: int, new_status: str, user: User, db: Session) -> dict:
    claim = db.get(Claim, claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")

    conflict = HTTPException(status_code=409, detail="Claim was already decided")
    if PLANTED_BUGS:
        # BUG: check, wait, then write without re-checking. Two requests can both pass the check.
        if db.scalar(select(Claim.status).where(Claim.id == claim_id)) != "PENDING":
            raise conflict
        time.sleep(0.05)
        db.execute(
            update(Claim)
            .where(Claim.id == claim_id)
            .values(status=new_status, decided_by=user.id)
            .execution_options(synchronize_session=False)
        )
    else:
        # One atomic statement: it only changes the row if the claim is still PENDING.
        result = db.execute(
            update(Claim)
            .where(Claim.id == claim_id, Claim.status == "PENDING")
            .values(status=new_status, decided_by=user.id)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount == 0:
            db.rollback()
            raise conflict
    db.commit()
    db.refresh(claim)
    return claim_dict(claim)


@app.post("/claims/{claim_id}/approve")
def approve_claim(
    claim_id: int,
    user: User = Depends(require_role("adjuster")),
    db: Session = Depends(get_db),
):
    return decide(claim_id, "APPROVED", user, db)


@app.post("/claims/{claim_id}/reject")
def reject_claim(
    claim_id: int,
    user: User = Depends(require_role("adjuster")),
    db: Session = Depends(get_db),
):
    return decide(claim_id, "REJECTED", user, db)


# ---------- web UI ----------
WEB_DIR = Path(__file__).resolve().parents[1] / "web"
app.mount("/app", StaticFiles(directory=WEB_DIR, html=True), name="web")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/app/")
