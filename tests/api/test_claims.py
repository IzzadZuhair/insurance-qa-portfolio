import uuid

import pytest
import requests

pytestmark = pytest.mark.regression  # every test in this file; see lessons/11-test-tags

ADJUSTER_ID = 3  # seeded user adjuster1


def submit(base_url, headers, **overrides):
    payload = {"policy_id": 1, "amount": 100, "reason": f"test-{uuid.uuid4()}"}
    payload.update(overrides)
    return requests.post(f"{base_url}/claims", json=payload, headers=headers)


# ---------- creating claims: valid ----------
@pytest.mark.smoke
@pytest.mark.tc("TC-API-010")
def test_create_claim_returns_pending_claim(base_url, auth_headers):
    response = submit(base_url, auth_headers, amount=1200, reason="Windscreen")
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING"
    assert body["amount"] == 1200
    assert body["policy_id"] == 1
    assert body["decided_by"] is None


@pytest.mark.sanity
@pytest.mark.tc("TC-API-011")
def test_amount_equal_to_coverage_limit_is_accepted(base_url, auth_headers):
    assert submit(base_url, auth_headers, amount=5000).status_code == 201


# ---------- creating claims: invalid input and boundaries ----------
@pytest.mark.tc("TC-API-012")
@pytest.mark.parametrize("amount", [0, -1, -500])
def test_amount_must_be_greater_than_zero(base_url, auth_headers, amount):
    assert submit(base_url, auth_headers, amount=amount).status_code == 422


@pytest.mark.sanity
@pytest.mark.tc("TC-API-013")
def test_amount_one_above_coverage_limit_is_rejected(base_url, auth_headers):
    response = submit(base_url, auth_headers, amount=5001)
    assert response.status_code == 422
    assert "coverage limit" in response.json()["detail"]


@pytest.mark.tc("TC-API-014")
@pytest.mark.parametrize("reason", ["", "   "])
def test_blank_reason_is_rejected(base_url, auth_headers, reason):
    assert submit(base_url, auth_headers, reason=reason).status_code == 422


@pytest.mark.tc("TC-API-015")
def test_reason_longer_than_200_characters_is_rejected(base_url, auth_headers):
    assert submit(base_url, auth_headers, reason="x" * 201).status_code == 422
    assert submit(base_url, auth_headers, reason="x" * 200).status_code == 201


@pytest.mark.tc("TC-API-016")
def test_amount_must_be_a_number(base_url, auth_headers):
    assert submit(base_url, auth_headers, amount="abc").status_code == 422


@pytest.mark.tc("TC-API-017")
def test_missing_policy_id_is_rejected(base_url, auth_headers):
    response = requests.post(
        f"{base_url}/claims", json={"amount": 100, "reason": "no policy"}, headers=auth_headers
    )
    assert response.status_code == 422


@pytest.mark.tc("TC-API-018")
def test_expired_policy_cannot_be_claimed(base_url, auth_headers):
    response = submit(base_url, auth_headers, policy_id=2)
    assert response.status_code == 422
    assert "not active" in response.json()["detail"]


@pytest.mark.tc("TC-API-019")
def test_cannot_claim_on_another_customers_policy(base_url, auth_headers):
    assert submit(base_url, auth_headers, policy_id=3).status_code == 404


@pytest.mark.tc("TC-API-020")
def test_unknown_policy_returns_not_found(base_url, auth_headers):
    assert submit(base_url, auth_headers, policy_id=999999).status_code == 404


# ---------- reading claims ----------
@pytest.mark.tc("TC-API-021")
def test_get_claim_by_id(base_url, auth_headers, new_claim_id):
    response = requests.get(f"{base_url}/claims/{new_claim_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == new_claim_id


@pytest.mark.sanity
@pytest.mark.tc("TC-API-022")
def test_customer_cannot_read_another_customers_claim(base_url, customer2_headers, new_claim_id):
    response = requests.get(f"{base_url}/claims/{new_claim_id}", headers=customer2_headers)
    assert response.status_code == 404


@pytest.mark.tc("TC-API-023")
def test_claim_list_shows_only_own_claims(base_url, customer2_headers, new_claim_id):
    response = requests.get(f"{base_url}/claims", headers=customer2_headers)
    assert response.status_code == 200
    assert new_claim_id not in [claim["id"] for claim in response.json()]


@pytest.mark.tc("TC-API-024")
def test_adjuster_sees_all_claims(base_url, adjuster_headers, new_claim_id):
    response = requests.get(f"{base_url}/claims", headers=adjuster_headers)
    assert new_claim_id in [claim["id"] for claim in response.json()]


# ---------- decisions ----------
@pytest.mark.smoke
@pytest.mark.tc("TC-API-025")
def test_adjuster_can_approve_a_pending_claim(base_url, adjuster_headers, new_claim_id):
    response = requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "APPROVED"
    assert response.json()["decided_by"] == ADJUSTER_ID


@pytest.mark.sanity
@pytest.mark.tc("TC-API-026")
def test_adjuster_can_reject_a_pending_claim(base_url, adjuster_headers, new_claim_id):
    response = requests.post(f"{base_url}/claims/{new_claim_id}/reject", headers=adjuster_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "REJECTED"


@pytest.mark.sanity
@pytest.mark.tc("TC-API-027")
def test_approving_twice_returns_conflict(base_url, adjuster_headers, new_claim_id):
    url = f"{base_url}/claims/{new_claim_id}/approve"
    assert requests.post(url, headers=adjuster_headers).status_code == 200
    assert requests.post(url, headers=adjuster_headers).status_code == 409


@pytest.mark.tc("TC-API-028")
def test_cannot_reject_a_claim_that_is_already_approved(base_url, adjuster_headers, new_claim_id):
    requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    response = requests.post(f"{base_url}/claims/{new_claim_id}/reject", headers=adjuster_headers)
    assert response.status_code == 409
    after = requests.get(f"{base_url}/claims/{new_claim_id}", headers=adjuster_headers).json()
    assert after["status"] == "APPROVED"


@pytest.mark.tc("TC-API-029")
def test_deciding_an_unknown_claim_returns_not_found(base_url, adjuster_headers):
    response = requests.post(f"{base_url}/claims/999999/approve", headers=adjuster_headers)
    assert response.status_code == 404
