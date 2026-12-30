"""Paying a claim.

TECHNIQUE: state transitions. Paying is allowed from one state only, so test every other state too:

    PENDING -> pay: no      REJECTED -> pay: no      APPROVED -> pay: yes      paid -> pay: no

WHY A SENIOR TESTS THIS: money that has left the company is hard to get back. Paying twice is the
worst failure in this app, so it is checked one after another and at the same moment.
"""
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests

from tests.helpers import approve_claim, create_claim, pay_claim

pytestmark = pytest.mark.regression


@pytest.mark.sanity
@pytest.mark.tc("TC-PAY-001")
def test_approved_claim_is_paid_in_full(base_url, auth_headers, adjuster_headers):
    claim_id = create_claim(base_url, auth_headers, amount=750)
    approve_claim(base_url, adjuster_headers, claim_id)

    response = pay_claim(base_url, adjuster_headers, claim_id)

    assert response.status_code == 201
    assert response.json()["claim_id"] == claim_id
    assert response.json()["amount"] == 750


@pytest.mark.sanity
@pytest.mark.tc("TC-PAY-002")
def test_pending_claim_cannot_be_paid(base_url, adjuster_headers, new_claim_id):
    response = pay_claim(base_url, adjuster_headers, new_claim_id)
    assert response.status_code == 409
    assert "approved" in response.json()["detail"]  # refused for the right reason


@pytest.mark.tc("TC-PAY-003")
def test_rejected_claim_cannot_be_paid(base_url, adjuster_headers, new_claim_id):
    requests.post(f"{base_url}/claims/{new_claim_id}/reject", headers=adjuster_headers)
    assert pay_claim(base_url, adjuster_headers, new_claim_id).status_code == 409


@pytest.mark.sanity
@pytest.mark.tc("TC-PAY-004")
def test_claim_cannot_be_paid_twice(base_url, adjuster_headers, new_claim_id):
    approve_claim(base_url, adjuster_headers, new_claim_id)
    assert pay_claim(base_url, adjuster_headers, new_claim_id).status_code == 201
    second = pay_claim(base_url, adjuster_headers, new_claim_id)
    assert second.status_code == 409
    assert "already paid" in second.json()["detail"]


@pytest.mark.tc("TC-PAY-005")
def test_five_payments_at_the_same_time_pay_once(base_url, adjuster_headers, new_claim_id, db):
    approve_claim(base_url, adjuster_headers, new_claim_id)

    with ThreadPoolExecutor(max_workers=5) as pool:
        waiting = [pool.submit(pay_claim, base_url, adjuster_headers, new_claim_id) for _ in range(5)]
    codes = sorted(response.result().status_code for response in waiting)

    assert codes == [201, 409, 409, 409, 409]
    # The answers are what the system says. The table is what it did.
    paid = db.execute("SELECT COUNT(*) FROM payments WHERE claim_id = :i", {"i": new_claim_id})
    assert paid.scalar() == 1


@pytest.mark.tc("TC-PAY-006")
def test_customer_cannot_pay_their_own_claim(
    base_url, auth_headers, adjuster_headers, new_claim_id
):
    approve_claim(base_url, adjuster_headers, new_claim_id)
    assert pay_claim(base_url, auth_headers, new_claim_id).status_code == 403


@pytest.mark.tc("TC-PAY-007")
def test_paying_an_unknown_claim(base_url, adjuster_headers):
    assert pay_claim(base_url, adjuster_headers, 999999).status_code == 404


@pytest.mark.tc("TC-PAY-008")
def test_who_can_see_a_payment(
    base_url, auth_headers, customer2_headers, adjuster_headers, new_claim_id
):
    url = f"{base_url}/claims/{new_claim_id}/payment"
    assert requests.get(url, headers=auth_headers).status_code == 404  # not paid yet

    approve_claim(base_url, adjuster_headers, new_claim_id)
    pay_claim(base_url, adjuster_headers, new_claim_id)

    assert requests.get(url, headers=auth_headers).json()["amount"] == 100
    assert requests.get(url, headers=customer2_headers).status_code == 404
