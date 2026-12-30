"""Concurrency: simultaneous requests must not corrupt data. See lessons/01-idempotency-concurrency.

A barrier makes every thread fire at the same instant. Without it the requests often run one
after another and the test proves nothing.
"""
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests

pytestmark = pytest.mark.regression  # every test in this file; see lessons/11-test-tags


def make_claim(base_url, headers, reason=None):
    response = requests.post(
        f"{base_url}/claims",
        json={"policy_id": 1, "amount": 100, "reason": reason or f"race-{uuid.uuid4()}"},
        headers=headers,
    )
    response.raise_for_status()
    return response.json()["id"]


def fire_together(calls):
    """Run each callable in its own thread, starting them all at the same moment."""
    barrier = threading.Barrier(len(calls))

    def run(call):
        barrier.wait()
        return call()

    with ThreadPoolExecutor(max_workers=len(calls)) as pool:
        futures = [pool.submit(run, call) for call in calls]
    return [future.result() for future in futures]


@pytest.mark.tc("TC-CON-001")
@pytest.mark.parametrize("attempt", range(20))
def test_approve_and_reject_at_the_same_time_only_one_wins(
    attempt, base_url, auth_headers, adjuster_headers
):
    # A fresh claim for every attempt: a race can appear in one run out of fifty.
    claim_id = make_claim(base_url, auth_headers)

    approve, reject = fire_together(
        [
            lambda: requests.post(f"{base_url}/claims/{claim_id}/approve", headers=adjuster_headers),
            lambda: requests.post(f"{base_url}/claims/{claim_id}/reject", headers=adjuster_headers),
        ]
    )

    # Assert the rule, not which request wins: exactly one succeeds and the other gets 409.
    assert sorted([approve.status_code, reject.status_code]) == [200, 409]
    final = requests.get(f"{base_url}/claims/{claim_id}", headers=adjuster_headers).json()["status"]
    winner = "APPROVED" if approve.status_code == 200 else "REJECTED"
    assert final == winner


@pytest.mark.sanity
@pytest.mark.tc("TC-CON-002")
def test_five_parallel_approvals_only_one_succeeds(base_url, auth_headers, adjuster_headers):
    claim_id = make_claim(base_url, auth_headers)

    responses = fire_together(
        [lambda: requests.post(f"{base_url}/claims/{claim_id}/approve", headers=adjuster_headers)] * 5
    )

    codes = sorted(r.status_code for r in responses)
    assert codes == [200, 409, 409, 409, 409]


@pytest.mark.tc("TC-CON-003")
def test_twenty_parallel_submissions_create_twenty_distinct_claims(
    base_url, auth_headers, db
):
    tag = f"burst-{uuid.uuid4()}"

    responses = fire_together(
        [
            lambda i=i: requests.post(
                f"{base_url}/claims",
                json={"policy_id": 1, "amount": 50, "reason": f"{tag}-{i}"},
                headers={**auth_headers, "Idempotency-Key": str(uuid.uuid4())},
            )
            for i in range(20)
        ]
    )

    assert all(r.status_code == 201 for r in responses)
    assert len({r.json()["id"] for r in responses}) == 20
    stored = db.execute(
        "SELECT COUNT(*) FROM claims WHERE reason LIKE :p", {"p": f"{tag}-%"}
    ).scalar()
    assert stored == 20
