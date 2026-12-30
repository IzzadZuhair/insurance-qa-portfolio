"""Claim history: who did what.

WHY A SENIOR TESTS THIS: when money goes missing, the history is the evidence. A successful action
must add exactly one line, and a refused action must add none.
"""
import pytest
import requests

from tests.helpers import approve_claim, pay_claim

pytestmark = pytest.mark.regression


def read_history(base_url, headers, claim_id):
    response = requests.get(f"{base_url}/claims/{claim_id}/history", headers=headers)
    assert response.status_code == 200
    return [(line["event"], line["by"]) for line in response.json()]


@pytest.mark.sanity
@pytest.mark.tc("TC-HIST-001")
def test_history_tells_the_whole_story_in_order(
    base_url, auth_headers, adjuster_headers, new_claim_id
):
    approve_claim(base_url, adjuster_headers, new_claim_id)
    pay_claim(base_url, adjuster_headers, new_claim_id)
    assert read_history(base_url, auth_headers, new_claim_id) == [
        ("SUBMITTED", "customer1"),
        ("APPROVED", "adjuster1"),
        ("PAID", "adjuster1"),
    ]


@pytest.mark.tc("TC-HIST-002")
def test_refused_actions_leave_no_line(base_url, auth_headers, adjuster_headers, new_claim_id):
    claim = f"{base_url}/claims/{new_claim_id}"
    # Three refusals: wrong role, not approved yet, and already decided.
    assert requests.post(f"{claim}/approve", headers=auth_headers).status_code == 403
    assert pay_claim(base_url, adjuster_headers, new_claim_id).status_code == 409
    assert requests.post(f"{claim}/reject", headers=adjuster_headers).status_code == 200
    assert requests.post(f"{claim}/approve", headers=adjuster_headers).status_code == 409

    events = [event for event, _ in read_history(base_url, adjuster_headers, new_claim_id)]
    assert events == ["SUBMITTED", "REJECTED"]


@pytest.mark.tc("TC-HIST-003")
def test_another_customer_cannot_read_the_history(base_url, customer2_headers, new_claim_id):
    response = requests.get(f"{base_url}/claims/{new_claim_id}/history", headers=customer2_headers)
    assert response.status_code == 404


@pytest.mark.tc("TC-HIST-004")
def test_history_cannot_be_changed_or_deleted(base_url, adjuster_headers, new_claim_id):
    url = f"{base_url}/claims/{new_claim_id}/history"
    for method in ("POST", "PUT", "DELETE"):
        assert requests.request(method, url, headers=adjuster_headers).status_code == 405
