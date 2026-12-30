"""Quotes and buying a policy.

TECHNIQUE: a decision table. The price depends on product AND age, so we write the combinations
as rows and test every row. The rules are at the top of app/api/policies.py.

WHY A SENIOR TESTS THIS: a wrong price is quiet. Nothing crashes; the company just loses money.
The mistakes sit where one age group ends and the next one starts.
"""
import pytest
import requests

pytestmark = pytest.mark.regression


def ask_quote(base_url, headers, **changes):
    """A valid quote request. A test changes only the field it is about."""
    body = {"product": "Motor", "age": 30, "coverage_limit": 10000}
    body.update(changes)
    return requests.post(f"{base_url}/quotes", json=body, headers=headers)


# ---------- quotes ----------
@pytest.mark.smoke
@pytest.mark.tc("TC-POL-001")
def test_quote_returns_a_price(base_url, auth_headers):
    response = ask_quote(base_url, auth_headers)
    assert response.status_code == 200
    assert response.json()["annual_premium"] == 300  # 3% of 10000


@pytest.mark.tc("TC-POL-002")
@pytest.mark.parametrize(
    "product, age, expected",
    [
        # The expected prices were worked out by hand. Never copy the formula from the app:
        # the test would then repeat the app's mistake and still pass.
        ("Motor", 20, 450),
        ("Motor", 40, 300),
        ("Motor", 70, 360),
        ("Travel", 20, 750),
        ("Travel", 40, 500),
        ("Travel", 70, 600),
        ("Home", 20, 150),
        ("Home", 40, 100),
        ("Home", 70, 120),
    ],
)
def test_price_for_each_product_and_age_group(base_url, auth_headers, product, age, expected):
    response = ask_quote(base_url, auth_headers, product=product, age=age)
    assert response.json()["annual_premium"] == expected


@pytest.mark.sanity
@pytest.mark.tc("TC-POL-003")
@pytest.mark.parametrize(
    "age, expected",
    [(18, 450), (25, 450), (26, 300), (59, 300), (60, 360), (75, 360)],
)
def test_price_at_the_edges_of_each_age_group(base_url, auth_headers, age, expected):
    assert ask_quote(base_url, auth_headers, age=age).json()["annual_premium"] == expected


@pytest.mark.tc("TC-POL-004")
@pytest.mark.parametrize("age", [17, 76, -1, 30.5, "thirty", None])
def test_invalid_age_is_refused(base_url, auth_headers, age):
    assert ask_quote(base_url, auth_headers, age=age).status_code == 422


@pytest.mark.tc("TC-POL-005")
@pytest.mark.parametrize(
    "coverage, status",
    [(0, 422), (999, 422), (1000, 200), (1500, 422), (50000, 200), (51000, 422)],
)
def test_coverage_limits(base_url, auth_headers, coverage, status):
    assert ask_quote(base_url, auth_headers, coverage_limit=coverage).status_code == status


@pytest.mark.tc("TC-POL-006")
def test_unknown_product_is_refused(base_url, auth_headers):
    assert ask_quote(base_url, auth_headers, product="Boat").status_code == 422


@pytest.mark.tc("TC-POL-007")
def test_quote_needs_a_login(base_url):
    assert ask_quote(base_url, headers=None).status_code == 401


# ---------- buying ----------
@pytest.mark.sanity
@pytest.mark.tc("TC-POL-008")
def test_bought_policy_is_active_and_can_be_claimed(base_url, auth_headers):
    order = {"product": "Home", "age": 40, "coverage_limit": 2000}
    bought = requests.post(f"{base_url}/policies", json=order, headers=auth_headers)
    assert bought.status_code == 201
    assert bought.json()["status"] == "ACTIVE"
    assert bought.json()["annual_premium"] == 20

    # Follow the data to the next feature: a policy that cannot be claimed is worthless.
    claim = {"policy_id": bought.json()["id"], "amount": 2000, "reason": "Broken door"}
    assert requests.post(f"{base_url}/claims", json=claim, headers=auth_headers).status_code == 201


@pytest.mark.tc("TC-POL-009")
def test_customer_cannot_choose_the_price(base_url, auth_headers):
    order = {"product": "Home", "age": 40, "coverage_limit": 2000, "annual_premium": 1}
    bought = requests.post(f"{base_url}/policies", json=order, headers=auth_headers)
    assert bought.json()["annual_premium"] == 20


@pytest.mark.tc("TC-POL-010")
def test_adjuster_cannot_buy_a_policy(base_url, adjuster_headers):
    order = {"product": "Home", "age": 40, "coverage_limit": 2000}
    response = requests.post(f"{base_url}/policies", json=order, headers=adjuster_headers)
    assert response.status_code == 403


@pytest.mark.tc("TC-POL-011")
def test_policy_list_shows_only_own_policies(base_url, auth_headers, customer2_headers):
    def ids(headers):
        return [policy["id"] for policy in requests.get(f"{base_url}/policies", headers=headers).json()]

    assert 1 in ids(auth_headers) and 3 not in ids(auth_headers)
    assert 3 in ids(customer2_headers) and 1 not in ids(customer2_headers)
