"""Idempotency: a retried request must not create a second claim. See lessons/01-idempotency-concurrency."""
import uuid
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests

pytestmark = pytest.mark.regression  # every test in this file; see lessons/11-test-tags


def post_claim(base_url, headers, key=None, **overrides):
    payload = {"policy_id": 1, "amount": 1200, "reason": "Windscreen"}
    payload.update(overrides)
    all_headers = dict(headers)
    if key:
        all_headers["Idempotency-Key"] = key
    return requests.post(f"{base_url}/claims", json=payload, headers=all_headers)


def count_claims(db, reason):
    return db.execute("SELECT COUNT(*) FROM claims WHERE reason = :r", {"r": reason}).scalar()


@pytest.mark.sanity
@pytest.mark.tc("TC-IDEM-001")
def test_same_key_and_payload_creates_one_claim(base_url, auth_headers, db):
    reason = f"idem-{uuid.uuid4()}"
    key = str(uuid.uuid4())

    first = post_claim(base_url, auth_headers, key, reason=reason)
    second = post_claim(base_url, auth_headers, key, reason=reason)

    assert first.status_code == 201
    assert second.status_code in (200, 201)
    assert second.json()["id"] == first.json()["id"]
    assert count_claims(db, reason) == 1


@pytest.mark.tc("TC-IDEM-002")
def test_replayed_response_is_marked_as_a_replay(base_url, auth_headers):
    key = str(uuid.uuid4())
    reason = f"idem-{uuid.uuid4()}"
    post_claim(base_url, auth_headers, key, reason=reason)
    second = post_claim(base_url, auth_headers, key, reason=reason)
    assert second.headers.get("Idempotent-Replay") == "true"


@pytest.mark.sanity
@pytest.mark.tc("TC-IDEM-003")
def test_same_key_with_different_payload_is_rejected(base_url, auth_headers, db):
    reason = f"idem-{uuid.uuid4()}"
    key = str(uuid.uuid4())

    first = post_claim(base_url, auth_headers, key, reason=reason, amount=1000)
    second = post_claim(base_url, auth_headers, key, reason=reason, amount=2000)

    assert first.status_code == 201
    assert second.status_code == 422
    stored = db.execute("SELECT amount FROM claims WHERE reason = :r", {"r": reason}).all()
    assert [row[0] for row in stored] == [1000]


@pytest.mark.tc("TC-IDEM-004")
def test_different_keys_with_same_payload_create_two_claims(base_url, auth_headers, db):
    reason = f"idem-{uuid.uuid4()}"
    first = post_claim(base_url, auth_headers, str(uuid.uuid4()), reason=reason)
    second = post_claim(base_url, auth_headers, str(uuid.uuid4()), reason=reason)
    assert first.json()["id"] != second.json()["id"]
    assert count_claims(db, reason) == 2


@pytest.mark.tc("TC-IDEM-005")
def test_requests_without_a_key_are_not_deduplicated(base_url, auth_headers, db):
    reason = f"idem-{uuid.uuid4()}"
    post_claim(base_url, auth_headers, reason=reason)
    post_claim(base_url, auth_headers, reason=reason)
    assert count_claims(db, reason) == 2


@pytest.mark.tc("TC-IDEM-006")
def test_ten_parallel_requests_with_one_key_create_one_claim(base_url, auth_headers, db):
    reason = f"idem-{uuid.uuid4()}"
    key = str(uuid.uuid4())

    with ThreadPoolExecutor(max_workers=10) as pool:
        responses = list(
            pool.map(lambda _: post_claim(base_url, auth_headers, key, reason=reason), range(10))
        )

    assert all(r.status_code in (200, 201, 409) for r in responses)
    ids = {r.json()["id"] for r in responses if r.status_code in (200, 201)}
    assert len(ids) == 1
    assert count_claims(db, reason) == 1


@pytest.mark.tc("TC-IDEM-007")
def test_a_key_is_scoped_to_the_user_who_sent_it(base_url, auth_headers, customer2_headers):
    key = str(uuid.uuid4())
    first = post_claim(base_url, auth_headers, key, reason="same key")
    other = post_claim(base_url, customer2_headers, key, reason="same key", policy_id=3)
    assert first.status_code == 201
    assert other.status_code == 201
    assert other.json()["id"] != first.json()["id"]


@pytest.mark.tc("TC-IDEM-008")
def test_a_failed_validation_does_not_use_up_the_key(base_url, auth_headers, db):
    reason = f"idem-{uuid.uuid4()}"
    key = str(uuid.uuid4())

    bad = post_claim(base_url, auth_headers, key, reason=reason, amount=-5)
    corrected = post_claim(base_url, auth_headers, key, reason=reason, amount=500)

    assert bad.status_code == 422
    assert corrected.status_code == 201
    assert count_claims(db, reason) == 1
