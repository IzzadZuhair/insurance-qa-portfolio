# 04 answers

```python
# file: tests/practice/test_04_db.py
import uuid

import pytest
import requests
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


# 1
def test_stored_reason_is_trimmed_and_matches_the_response(base_url, auth_headers, db):
    reason = f"Broken mirror {uuid.uuid4()}"
    response = requests.post(
        f"{base_url}/claims",
        json={"policy_id": 1, "amount": 100, "reason": f"  {reason}  "},
        headers=auth_headers,
    )
    assert response.status_code == 201
    stored = db.execute(
        "SELECT reason FROM claims WHERE id = :i", {"i": response.json()["id"]}
    ).scalar()
    assert stored == reason
    assert response.json()["reason"] == stored


# 2
def test_refused_decision_does_not_change_the_row(base_url, adjuster_headers, new_claim_id, db):
    def read_row():
        return tuple(db.execute("SELECT * FROM claims WHERE id = :i", {"i": new_claim_id}).first())

    url = f"{base_url}/claims/{new_claim_id}"
    assert requests.post(f"{url}/approve", headers=adjuster_headers).status_code == 200
    before = read_row()
    assert requests.post(f"{url}/reject", headers=adjuster_headers).status_code == 409
    assert read_row() == before


# 3
@pytest.mark.parametrize(
    "sql, rule",
    [
        (
            "INSERT INTO policies (id, owner_id, product, coverage_limit, status) "
            "VALUES (900, 1, 'Motor', 0, 'ACTIVE')",
            "ck_policies_limit_positive",
        ),
        (
            "INSERT INTO users (id, username, password, role) VALUES (900, 'boss', 'x', 'manager')",
            "ck_users_role",
        ),
        (
            "INSERT INTO users (id, username, password, role) "
            "VALUES (901, 'customer1', 'x', 'customer')",
            "username",
        ),
    ],
)
def test_database_refuses_bad_rows(db, sql, rule):
    with pytest.raises(IntegrityError) as error:
        with db.engine.begin() as connection:
            connection.execute(text(sql))
    assert rule in str(error.value.orig)


# 4
@pytest.mark.parametrize(
    "bad_rows",
    [
        "SELECT COUNT(*) FROM claims WHERE status IN ('APPROVED', 'REJECTED') AND decided_by IS NULL",
        "SELECT COUNT(*) FROM claims WHERE status = 'PENDING' AND decided_by IS NOT NULL",
        "SELECT COUNT(*) FROM claims c JOIN policies p ON p.id = c.policy_id "
        "WHERE c.amount > p.coverage_limit",
        "SELECT COUNT(*) FROM claims c JOIN users u ON u.id = c.decided_by "
        "WHERE u.role <> 'adjuster'",
    ],
    ids=["decided-without-adjuster", "pending-with-adjuster", "above-limit", "wrong-role"],
)
def test_data_is_healthy(base_url, auth_headers, adjuster_headers, new_claim_id, db, bad_rows):
    # Give the checks something to find: a decided claim, a pending one, and an attempt over the limit.
    requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    for amount in (100, 5001):
        requests.post(
            f"{base_url}/claims",
            json={"policy_id": 1, "amount": amount, "reason": "health check"},
            headers=auth_headers,
        )
    assert db.execute(bad_rows).scalar() == 0
```

**3.** `IntegrityError`. Checking for the rule's name in the message proves the reason. Otherwise the test would also pass if the insert failed because of a duplicate ID.

**4.** Create data through the API first. With `PLANTED_BUGS=1`, the `above-limit` case fails: 5001 is accepted and stored. Try it.

**5.** SQLite checks foreign keys only on connections that run `PRAGMA foreign_keys=ON`. The app and the tests do so in `make_engine`; the SQL prompt does not. The lesson: a rule can depend on **how** you connect, so a script or an import tool can put in data that the app never could. PostgreSQL always enforces foreign keys.

**6.** A trade-off. A check constraint normally sees only its own row, and the limit is in another table. It would need a trigger, or a copy of the limit in each claim. Many teams keep this rule in the API and run a health check like exercise 4 regularly.
