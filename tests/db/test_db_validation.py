"""Database validation: schema, constraints and what the API really stored."""
import uuid

import pytest
import requests
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

pytestmark = pytest.mark.regression  # every test in this file; see lessons/11-test-tags


def insert_claim(db, policy_id=1, amount=100, status="PENDING", reason="db-test"):
    with db.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO claims (policy_id, amount, reason, status, created_at) "
                "VALUES (:p, :a, :r, :s, '2026-01-01 00:00:00')"
            ),
            {"p": policy_id, "a": amount, "r": reason, "s": status},
        )


@pytest.mark.smoke
@pytest.mark.tc("TC-DB-001")
def test_expected_tables_exist(server, db):
    tables = set(inspect(db.engine).get_table_names())
    assert {"users", "policies", "claims", "idempotency_records"} <= tables


@pytest.mark.tc("TC-DB-002")
def test_database_rejects_a_non_positive_claim_amount(server, db):
    with pytest.raises(IntegrityError):
        insert_claim(db, amount=-5)
    with pytest.raises(IntegrityError):
        insert_claim(db, amount=0)


@pytest.mark.tc("TC-DB-003")
def test_database_rejects_a_claim_for_an_unknown_policy(server, db):
    with pytest.raises(IntegrityError):
        insert_claim(db, policy_id=999999)


@pytest.mark.tc("TC-DB-004")
def test_database_rejects_an_unknown_claim_status(server, db):
    with pytest.raises(IntegrityError):
        insert_claim(db, status="PAID")


@pytest.mark.tc("TC-DB-005")
def test_idempotency_key_is_unique_per_user(server, db):
    key = str(uuid.uuid4())
    sql = text(
        "INSERT INTO idempotency_records (key, user_id, request_hash) VALUES (:k, 1, 'hash')"
    )
    with pytest.raises(IntegrityError):
        with db.engine.begin() as connection:
            connection.execute(sql, {"k": key})
            connection.execute(sql, {"k": key})


@pytest.mark.sanity
@pytest.mark.tc("TC-DB-006")
def test_claim_created_by_the_api_is_stored_correctly(base_url, auth_headers, db):
    reason = f"db-{uuid.uuid4()}"
    response = requests.post(
        f"{base_url}/claims",
        json={"policy_id": 1, "amount": 777, "reason": reason},
        headers=auth_headers,
    )
    assert response.status_code == 201

    row = db.execute(
        "SELECT policy_id, amount, status, decided_by FROM claims WHERE id = :i",
        {"i": response.json()["id"]},
    ).first()
    assert tuple(row) == (1, 777, "PENDING", None)


@pytest.mark.sanity
@pytest.mark.tc("TC-DB-007")
def test_rejected_request_leaves_no_row_behind(base_url, auth_headers, db):
    reason = f"db-{uuid.uuid4()}"
    response = requests.post(
        f"{base_url}/claims",
        json={"policy_id": 1, "amount": -10, "reason": reason},
        headers=auth_headers,
    )
    assert response.status_code == 422
    count = db.execute("SELECT COUNT(*) FROM claims WHERE reason = :r", {"r": reason}).scalar()
    assert count == 0


@pytest.mark.tc("TC-DB-008")
def test_decision_is_recorded_with_the_deciding_user(
    base_url, adjuster_headers, new_claim_id, db
):
    requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    row = db.execute(
        "SELECT status, decided_by FROM claims WHERE id = :i", {"i": new_claim_id}
    ).first()
    assert tuple(row) == ("APPROVED", 3)


@pytest.mark.tc("TC-DB-009")
def test_no_claim_points_to_a_missing_policy(server, db):
    orphans = db.execute(
        "SELECT COUNT(*) FROM claims c LEFT JOIN policies p ON p.id = c.policy_id "
        "WHERE p.id IS NULL"
    ).scalar()
    assert orphans == 0


@pytest.mark.tc("TC-DB-010")
def test_idempotency_record_stores_the_original_response(base_url, auth_headers, db):
    key = str(uuid.uuid4())
    response = requests.post(
        f"{base_url}/claims",
        json={"policy_id": 1, "amount": 250, "reason": f"db-{uuid.uuid4()}"},
        headers={**auth_headers, "Idempotency-Key": key},
    )
    record = db.execute(
        "SELECT status_code, response_body FROM idempotency_records WHERE key = :k", {"k": key}
    ).first()
    assert record[0] == 201
    assert f'"id": {response.json()["id"]}' in record[1]
