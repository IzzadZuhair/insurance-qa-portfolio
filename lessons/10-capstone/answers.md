# 10 answers

One good solution. Yours can differ and still be right.

## The app
In `app/api/models.py`, in `Claim`:
```python
        CheckConstraint(
            "status IN ('PENDING', 'APPROVED', 'REJECTED', 'WITHDRAWN')", name="ck_claims_status"
        ),
```

In `app/api/main.py`, after `reject_claim`:
```python
@app.post("/claims/{claim_id}/withdraw")
def withdraw_claim(
    claim_id: int,
    user: User = Depends(require_role("customer")),
    db: Session = Depends(get_db),
):
    claim = db.get(Claim, claim_id)
    if claim is None or db.get(Policy, claim.policy_id).owner_id != user.id:
        raise HTTPException(status_code=404, detail="Claim not found")

    # One atomic statement, as in decide(): only a claim that is still PENDING can change.
    result = db.execute(
        update(Claim)
        .where(Claim.id == claim_id, Claim.status == "PENDING")
        .values(status="WITHDRAWN")
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 0:
        db.rollback()
        raise HTTPException(status_code=409, detail="Claim can no longer be withdrawn")
    add_event(db, claim_id, "WITHDRAWN", user.id)
    db.commit()
    db.refresh(claim)
    return claim_dict(claim)
```

In `list_claims`, the filter must know the new status:
```python
    status: Literal["PENDING", "APPROVED", "REJECTED", "WITHDRAWN"] | None = None,
```
Add `<option value="WITHDRAWN">Withdrawn</option>` to the status filter in `app/web/index.html`.

In `app/web/app.js`, in `loadClaims`, replace the `if (role === "adjuster" ...)` line and the `for` line below it:
```js
      if (c.status === "PENDING") {
        for (const action of role === "adjuster" ? ["approve", "reject"] : ["withdraw"]) {
```
The rest of the loop already works: it builds the label, the test ID and the address from `action`.

## API and database tests
```python
# file: tests/api/test_withdraw.py
"""Withdrawing a claim: only the owner, only while it is pending, and never together with a decision."""
import pytest
import requests

from tests.api.test_concurrency import fire_together, make_claim

pytestmark = pytest.mark.regression


def withdraw(base_url, claim_id, headers=None):
    return requests.post(f"{base_url}/claims/{claim_id}/withdraw", headers=headers)


def stored(db, claim_id):
    row = db.execute("SELECT status, decided_by FROM claims WHERE id = :i", {"i": claim_id}).first()
    return tuple(row)


@pytest.mark.tc("TC-WD-001")
def test_owner_can_withdraw_a_pending_claim(base_url, auth_headers, new_claim_id, db):
    response = withdraw(base_url, new_claim_id, auth_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "WITHDRAWN"
    assert stored(db, new_claim_id) == ("WITHDRAWN", None)


@pytest.mark.tc("TC-WD-002")
def test_withdraw_requires_a_token(base_url, new_claim_id, db):
    assert withdraw(base_url, new_claim_id).status_code == 401
    assert stored(db, new_claim_id) == ("PENDING", None)


@pytest.mark.tc("TC-WD-003")
def test_adjuster_cannot_withdraw(base_url, adjuster_headers, new_claim_id, db):
    assert withdraw(base_url, new_claim_id, adjuster_headers).status_code == 403
    assert stored(db, new_claim_id) == ("PENDING", None)


@pytest.mark.tc("TC-WD-004")
def test_another_customer_cannot_withdraw(base_url, customer2_headers, new_claim_id, db):
    assert withdraw(base_url, new_claim_id, customer2_headers).status_code == 404
    assert stored(db, new_claim_id) == ("PENDING", None)


@pytest.mark.tc("TC-WD-005")
def test_withdrawing_an_unknown_claim_returns_not_found(base_url, auth_headers):
    response = withdraw(base_url, 999999, auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Claim not found"


@pytest.mark.tc("TC-WD-006")
def test_decided_claim_cannot_be_withdrawn(
    base_url, auth_headers, adjuster_headers, new_claim_id, db
):
    requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    assert withdraw(base_url, new_claim_id, auth_headers).status_code == 409
    assert stored(db, new_claim_id) == ("APPROVED", 3)


@pytest.mark.tc("TC-WD-007")
def test_withdrawn_claim_cannot_be_approved(
    base_url, auth_headers, adjuster_headers, new_claim_id, db
):
    assert withdraw(base_url, new_claim_id, auth_headers).status_code == 200
    response = requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    assert response.status_code == 409
    assert stored(db, new_claim_id) == ("WITHDRAWN", None)


@pytest.mark.tc("TC-WD-008")
@pytest.mark.parametrize("attempt", range(20))
def test_withdraw_and_approve_at_the_same_time_only_one_wins(
    attempt, base_url, auth_headers, adjuster_headers, db
):
    claim_id = make_claim(base_url, auth_headers)
    withdrawn, approved = fire_together(
        [
            lambda: withdraw(base_url, claim_id, auth_headers),
            lambda: requests.post(f"{base_url}/claims/{claim_id}/approve", headers=adjuster_headers),
        ]
    )
    assert sorted([withdrawn.status_code, approved.status_code]) == [200, 409]
    expected = ("WITHDRAWN", None) if withdrawn.status_code == 200 else ("APPROVED", 3)
    assert stored(db, claim_id) == expected
```

## Web test
```python
# file: tests/web/test_withdraw.py
import pytest
from playwright.sync_api import expect

from tests.web.pages import PortalPage

pytestmark = pytest.mark.regression


@pytest.mark.tc("TC-WD-009")
def test_customer_can_withdraw_a_claim(page, base_url, new_claim_id):
    portal = PortalPage(page, base_url).open()
    portal.login("customer1")
    button = page.get_by_test_id(f"withdraw-{new_claim_id}")
    button.click()
    expect(portal.status(new_claim_id)).to_have_text("WITHDRAWN")
    expect(button).to_have_count(0)
```

A fast second click sends a second request. The API answers 409 and the page shows a message, but the claim is still withdrawn once. The data is safe; a friendlier page would disable the button after the first click.

## The planted-bugs check
With `PLANTED_BUGS=1`, `decide` checks first and writes 50 milliseconds later. A withdrawal can land in that gap and then be overwritten by the approval. TC-WD-008 catches it, so add it to `EXPECTED` in `tools/check_planted_bugs.py`:
```python
    "test_withdraw_and_approve_at_the_same_time_only_one_wins": "PB-2, TC-WD-008",
```
Update the table in `docs/bugs/README.md` too.

## 8. Which test catches what
| Sabotage | Caught by |
| --- | --- |
| No `PENDING` condition | TC-WD-006 and TC-WD-008 |
| No ownership check | TC-WD-004 |
| No button | TC-WD-009 |

No test here checks the filter or the history line. Add one for each: that is the "next feature" question from lesson 13.

## Worth mentioning in your pull request
- An adjuster who approves a withdrawn claim is told "Claim was already decided". That is not quite true. Ask whether the wording matters.
- Existing databases need a migration for the new status.
