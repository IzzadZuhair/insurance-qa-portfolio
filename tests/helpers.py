"""Small helpers that several test files share. Each one is a single step a user could take."""
import uuid

import requests


def unique(word: str) -> str:
    """A text that no other test uses, so a test can find its own data again."""
    return f"{word}-{uuid.uuid4()}"


def create_claim(base_url, headers, amount=100, reason=None, policy_id=1) -> int:
    """Submit a valid claim and return its ID."""
    body = {"policy_id": policy_id, "amount": amount, "reason": reason or unique("claim")}
    response = requests.post(f"{base_url}/claims", json=body, headers=headers)
    assert response.status_code == 201, response.text  # stop here if the preparation failed
    return response.json()["id"]


def approve_claim(base_url, adjuster_headers, claim_id) -> None:
    response = requests.post(f"{base_url}/claims/{claim_id}/approve", headers=adjuster_headers)
    assert response.status_code == 200, response.text


def pay_claim(base_url, headers, claim_id):
    """Send the payment request and return the whole response, so the test can check it."""
    return requests.post(f"{base_url}/claims/{claim_id}/payment", headers=headers)
