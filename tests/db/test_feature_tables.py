"""What the newer features really stored. Each test acts through the API and then reads with SQL.

In DevTools you see what the server SAYS. Only the database shows what it DID.
"""
import pytest
import requests
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from tests.helpers import approve_claim, create_claim, pay_claim, unique

pytestmark = pytest.mark.regression

ADJUSTER_ID = 3  # seeded user adjuster1


def count(db, table, claim_id):
    # The table name comes from this file, never from a user, so an f-string is safe here.
    return db.execute(f"SELECT COUNT(*) FROM {table} WHERE claim_id = :i", {"i": claim_id}).scalar()


@pytest.mark.tc("TC-POL-101")
def test_bought_policy_is_stored_for_the_right_owner(base_url, customer2_headers, db):
    order = {"product": "Travel", "age": 65, "coverage_limit": 4000}
    policy = requests.post(f"{base_url}/policies", json=order, headers=customer2_headers).json()
    row = db.execute(
        "SELECT owner_id, product, coverage_limit, status, annual_premium FROM policies WHERE id = :i",
        {"i": policy["id"]},
    ).first()
    assert tuple(row) == (2, "Travel", 4000, "ACTIVE", 240)


@pytest.mark.tc("TC-POL-102")
def test_quote_saves_nothing(base_url, auth_headers, db):
    before = db.execute("SELECT COUNT(*) FROM policies").scalar()
    body = {"product": "Motor", "age": 30, "coverage_limit": 1000}
    assert requests.post(f"{base_url}/quotes", json=body, headers=auth_headers).status_code == 200
    assert db.execute("SELECT COUNT(*) FROM policies").scalar() == before


@pytest.mark.sanity
@pytest.mark.tc("TC-PAY-101")
def test_payment_row_matches_the_claim(base_url, auth_headers, adjuster_headers, db):
    claim_id = create_claim(base_url, auth_headers, amount=820)
    approve_claim(base_url, adjuster_headers, claim_id)
    pay_claim(base_url, adjuster_headers, claim_id)
    # JOIN puts the two rows side by side, so we can compare the amounts.
    row = db.execute(
        "SELECT c.amount, p.amount, p.paid_by FROM payments p JOIN claims c ON c.id = p.claim_id "
        "WHERE c.id = :i",
        {"i": claim_id},
    ).first()
    assert tuple(row) == (820, 820, ADJUSTER_ID)


@pytest.mark.tc("TC-PAY-102")
def test_refused_payment_stores_nothing(base_url, adjuster_headers, new_claim_id, db):
    assert pay_claim(base_url, adjuster_headers, new_claim_id).status_code == 409
    assert count(db, "payments", new_claim_id) == 0


@pytest.mark.tc("TC-PAY-103")
def test_database_itself_refuses_a_second_payment(base_url, adjuster_headers, new_claim_id, db):
    # Skip the API. The last line of defence must hold even if the API has a bug.
    approve_claim(base_url, adjuster_headers, new_claim_id)
    pay_claim(base_url, adjuster_headers, new_claim_id)
    with pytest.raises(IntegrityError):
        with db.engine.begin() as connection:
            connection.execute(
                text(
                    "INSERT INTO payments (claim_id, amount, paid_by, paid_at) "
                    "VALUES (:i, 100, 3, '2026-01-01 00:00:00')"
                ),
                {"i": new_claim_id},
            )
    assert count(db, "payments", new_claim_id) == 1


@pytest.mark.tc("TC-NOTE-101")
def test_note_is_stored_trimmed_with_its_author(base_url, auth_headers, new_claim_id, db):
    note = unique("note")
    body = {"text": f"  {note}  "}
    requests.post(f"{base_url}/claims/{new_claim_id}/notes", json=body, headers=auth_headers)
    row = db.execute(
        "SELECT text, author_id FROM claim_notes WHERE claim_id = :i", {"i": new_claim_id}
    ).first()
    assert tuple(row) == (note, 1)


@pytest.mark.tc("TC-HIST-101")
def test_retried_submission_adds_one_history_line(base_url, auth_headers, db):
    # Two features meet here: idempotency and history. Bugs like to hide between features.
    headers = {**auth_headers, "Idempotency-Key": unique("key")}
    body = {"policy_id": 1, "amount": 100, "reason": unique("retry")}
    first = requests.post(f"{base_url}/claims", json=body, headers=headers).json()
    requests.post(f"{base_url}/claims", json=body, headers=headers)
    assert count(db, "claim_events", first["id"]) == 1


@pytest.mark.tc("TC-DASH-101")
def test_dashboard_agrees_with_sql(base_url, auth_headers, adjuster_headers, db):
    # Make sure there is something to add up. Comparing 0 with 0 proves nothing.
    claim_id = create_claim(base_url, auth_headers, amount=130)
    approve_claim(base_url, adjuster_headers, claim_id)
    pay_claim(base_url, adjuster_headers, claim_id)

    shown = requests.get(f"{base_url}/dashboard", headers=adjuster_headers).json()

    assert shown["total_claims"] == db.execute("SELECT COUNT(*) FROM claims").scalar()
    approved = db.execute("SELECT SUM(amount) FROM claims WHERE status = 'APPROVED'").scalar()
    assert shown["approved_amount"] == approved
    assert shown["paid_amount"] == db.execute("SELECT SUM(amount) FROM payments").scalar()
