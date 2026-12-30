# F5 answers

```python
# file: tests/practice/test_f5.py
import pytest
import requests


def test_health(base_url):
    response = requests.get(f"{base_url}/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_new_claim_is_pending(base_url, auth_headers, new_claim_id):
    claim = requests.get(f"{base_url}/claims/{new_claim_id}", headers=auth_headers).json()
    assert claim["status"] == "PENDING"
    assert claim["amount"] == 100


@pytest.fixture
def approved_claim_id(base_url, adjuster_headers, new_claim_id):
    response = requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    response.raise_for_status()
    return new_claim_id


def test_approved_claim_cannot_be_approved_again(base_url, adjuster_headers, approved_claim_id):
    url = f"{base_url}/claims/{approved_claim_id}/approve"
    assert requests.post(url, headers=adjuster_headers).status_code == 409


def test_owner_sees_the_approval(base_url, auth_headers, approved_claim_id):
    claim = requests.get(f"{base_url}/claims/{approved_claim_id}", headers=auth_headers).json()
    assert claim["status"] == "APPROVED"


@pytest.mark.parametrize("username", ["customer1", "customer2"])
def test_customers_can_log_in(base_url, username):
    response = requests.post(
        f"{base_url}/auth/login", json={"username": username, "password": "pass123"}
    )
    assert response.status_code == 200
    assert response.json()["role"] == "customer"
```

**2.** You ask for `base_url`, `auth_headers` and `new_claim_id`. They bring in `server` and `policy_id`.

**3.** `raise_for_status()` in the fixture matters. If the approval fails, you want the error there, not a confusing failure later. pytest reports a problem in a fixture as **ERROR** and a false assertion as **FAILED**.

**5.**
1. `server`, `base_url`, `auth_headers`, `adjuster_headers` and `policy_id` are `S`. `new_claim_id` and `approved_claim_id` are `F`.
2. `ScopeMismatch`: a fixture that lives for the whole session cannot depend on one that is thrown away after each test.
3. The expression with the real values filled in, such as `assert 409 == 200`.

**6.** For example, "adjuster can approve" and "adjuster can reject". Whichever runs second gets 409, because the claim is already decided. Tests that depend on order are hard to debug, and cannot safely be run in parallel.
