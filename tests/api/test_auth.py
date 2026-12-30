import pytest
import requests

pytestmark = pytest.mark.regression  # every test in this file; see lessons/11-test-tags


@pytest.mark.smoke
@pytest.mark.tc("TC-API-001")
def test_login_with_valid_credentials_returns_token(base_url):
    response = requests.post(
        f"{base_url}/auth/login", json={"username": "customer1", "password": "pass123"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "customer"
    assert body["token"]


@pytest.mark.sanity
@pytest.mark.tc("TC-API-002")
def test_login_with_wrong_password_is_rejected(base_url):
    response = requests.post(
        f"{base_url}/auth/login", json={"username": "customer1", "password": "wrong"}
    )
    assert response.status_code == 401


@pytest.mark.tc("TC-API-003")
def test_login_without_password_is_rejected_as_invalid(base_url):
    response = requests.post(f"{base_url}/auth/login", json={"username": "customer1"})
    assert response.status_code == 422


@pytest.mark.sanity
@pytest.mark.tc("TC-API-004")
def test_claims_endpoint_requires_a_token(base_url):
    assert requests.get(f"{base_url}/claims").status_code == 401
    bad = requests.get(f"{base_url}/claims", headers={"Authorization": "Bearer nope"})
    assert bad.status_code == 401


@pytest.mark.sanity
@pytest.mark.tc("TC-API-005")
def test_customer_cannot_approve_a_claim(base_url, auth_headers, new_claim_id):
    response = requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=auth_headers)
    assert response.status_code == 403


@pytest.mark.tc("TC-API-006")
def test_adjuster_cannot_submit_a_claim(base_url, adjuster_headers, policy_id):
    response = requests.post(
        f"{base_url}/claims",
        json={"policy_id": policy_id, "amount": 100, "reason": "not allowed"},
        headers=adjuster_headers,
    )
    assert response.status_code == 403
