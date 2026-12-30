"""Totals at the top of the page.

TECHNIQUE: before and after. Other tests add claims too, so we do not know the exact totals.
We do know how much they must change.

WHY A SENIOR TESTS THIS: people make decisions with these numbers, and a wrong total still looks
like a number. Compare it with a second source, here SQL (TC-DASH-101).
"""
import pytest
import requests

from tests.helpers import approve_claim, create_claim, pay_claim

pytestmark = pytest.mark.regression


def read_totals(base_url, headers):
    response = requests.get(f"{base_url}/dashboard", headers=headers)
    assert response.status_code == 200
    return response.json()


def changes(before, after):
    return {name: after[name] - before[name] for name in before}


@pytest.mark.sanity
@pytest.mark.tc("TC-DASH-001")
def test_totals_follow_a_claim_from_start_to_payment(base_url, auth_headers, adjuster_headers):
    start = read_totals(base_url, auth_headers)

    claim_id = create_claim(base_url, auth_headers, amount=400)
    assert changes(start, read_totals(base_url, auth_headers)) == {
        "total_claims": 1, "pending_claims": 1, "approved_amount": 0, "paid_amount": 0,
    }

    approve_claim(base_url, adjuster_headers, claim_id)
    assert changes(start, read_totals(base_url, auth_headers)) == {
        "total_claims": 1, "pending_claims": 0, "approved_amount": 400, "paid_amount": 0,
    }

    pay_claim(base_url, adjuster_headers, claim_id)
    assert changes(start, read_totals(base_url, auth_headers)) == {
        "total_claims": 1, "pending_claims": 0, "approved_amount": 400, "paid_amount": 400,
    }


@pytest.mark.tc("TC-DASH-002")
def test_rejected_claim_adds_no_money(base_url, auth_headers, adjuster_headers):
    start = read_totals(base_url, auth_headers)
    claim_id = create_claim(base_url, auth_headers, amount=400)
    requests.post(f"{base_url}/claims/{claim_id}/reject", headers=adjuster_headers)
    assert changes(start, read_totals(base_url, auth_headers)) == {
        "total_claims": 1, "pending_claims": 0, "approved_amount": 0, "paid_amount": 0,
    }


@pytest.mark.tc("TC-DASH-003")
def test_totals_count_only_own_claims(base_url, auth_headers, customer2_headers, adjuster_headers):
    other_customer = read_totals(base_url, customer2_headers)
    adjuster = read_totals(base_url, adjuster_headers)
    create_claim(base_url, auth_headers)
    assert read_totals(base_url, customer2_headers) == other_customer
    assert read_totals(base_url, adjuster_headers)["total_claims"] == adjuster["total_claims"] + 1


@pytest.mark.tc("TC-DASH-004")
def test_totals_need_a_login(base_url):
    assert requests.get(f"{base_url}/dashboard").status_code == 401
