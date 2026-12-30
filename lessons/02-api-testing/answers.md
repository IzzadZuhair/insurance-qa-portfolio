# 02 answers

```python
# file: tests/practice/test_02_api.py
import uuid

import pytest
import requests


def submit(base_url, headers, **overrides):
    payload = {"policy_id": 1, "amount": 100, "reason": f"practice-{uuid.uuid4()}"}
    payload.update(overrides)
    return requests.post(f"{base_url}/claims", json=payload, headers=headers)


# 1
@pytest.mark.parametrize("amount, expected", [(1, 201), (9999, 201), (10000, 201), (10001, 422)])
def test_limit_of_policy_3(base_url, customer2_headers, amount, expected):
    response = submit(base_url, customer2_headers, policy_id=3, amount=amount)
    assert response.status_code == expected
    if expected == 422:
        assert "coverage limit" in response.json()["detail"]


# 2
def test_rejected_claim_cannot_be_approved(base_url, adjuster_headers, new_claim_id):
    url = f"{base_url}/claims/{new_claim_id}"
    assert requests.post(f"{url}/reject", headers=adjuster_headers).status_code == 200
    assert requests.post(f"{url}/approve", headers=adjuster_headers).status_code == 409
    assert requests.get(url, headers=adjuster_headers).json()["status"] == "REJECTED"


# 3
def test_client_cannot_choose_the_status(base_url, auth_headers):
    response = submit(base_url, auth_headers, status="APPROVED")
    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"


# 4
@pytest.mark.parametrize(
    "user, action", [("customer", "approve"), ("customer", "reject"), ("adjuster", "submit")]
)
def test_forbidden_actions(base_url, auth_headers, adjuster_headers, new_claim_id, user, action):
    headers = auth_headers if user == "customer" else adjuster_headers
    if action == "submit":
        response = submit(base_url, headers)
    else:
        response = requests.post(f"{base_url}/claims/{new_claim_id}/{action}", headers=headers)
    assert response.status_code == 403


# 5: a real defect, not fixed yet
@pytest.mark.xfail(strict=True, reason="the API accepts true as an amount of 1")
def test_amount_true_is_rejected(base_url, auth_headers):
    assert submit(base_url, auth_headers, amount=True).status_code == 422
```

**1.** Only 10001 catches it: the buggy build accepts it with 201.

**3.** Ignoring the extra field (201 and `PENDING`) is what the app does. Refusing it with 422 would also be a good design. What must never happen is a claim that starts as `APPROVED`. This attack is called **mass assignment**.

**5. What you should find**

| Sent | Result | Judgement |
| --- | --- | --- |
| `"100"` | accepted as 100 | lenient; ask whether that is wanted |
| `10.5` | 422 | fine |
| `10.0` | accepted as 10 | fine |
| `true` | **accepted as RM 1** | a defect: true is not an amount |
| `null` | 422 | fine |

The cause is that Pydantic, the library that checks the body, converts types by default. `amount: int = Field(gt=0, strict=True)` in `ClaimIn` stops it, and would also refuse `"100"` and `10.0`. So agree on the requirement first.

`xfail` means "this is expected to fail because of a known defect". With `strict=True`, the run fails once the defect is fixed, which reminds you to remove the marker.

**Claims adding up:** two claims of 5000 on policy 1 are both accepted, and both can be approved. The rule is applied per claim. Whether the limit should be per claim or in total is a question for the product owner. Do not report it as a certain bug; report it as a **missing requirement with a money risk**.
