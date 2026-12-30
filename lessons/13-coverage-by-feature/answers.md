# 13 answers

```python
# file: tests/practice/test_13_coverage.py
import requests


def buy(base_url, headers, **changes):
    order = {"product": "Home", "age": 40, "coverage_limit": 2000}
    order.update(changes)
    return requests.post(f"{base_url}/policies", json=order, headers=headers)


def count_policies(db):
    return db.execute("SELECT COUNT(*) FROM policies").scalar()


# 3
def test_buying_refuses_an_invalid_age(base_url, auth_headers, db):
    before = count_policies(db)
    assert buy(base_url, auth_headers, age=17).status_code == 422
    assert count_policies(db) == before


# 4: this shows what happens today, not what is right
def test_a_repeated_purchase_creates_two_policies(base_url, auth_headers, db):
    before = count_policies(db)
    buy(base_url, auth_headers)
    buy(base_url, auth_headers)
    assert count_policies(db) == before + 2


# 5
def test_claim_above_the_limit_of_a_bought_policy(base_url, auth_headers):
    policy_id = buy(base_url, auth_headers).json()["id"]
    claim = {"policy_id": policy_id, "amount": 2001, "reason": "Broken door"}
    response = requests.post(f"{base_url}/claims", json=claim, headers=auth_headers)
    assert response.status_code == 422
    assert "coverage limit" in response.json()["detail"]
```

**1.** Compare with the eight questions, not with the number of tests. One case that the suite does not have: the same note sent twice.

**2.** No. The numbers count tests, not risk. Concurrency is one difficult question, and its three tests answer it well. History has no web test of its own, but TC-PAY-201 and 202 look at it in the browser. A dash is a reason to ask, not a fault.

**3.** It is refused, because buying uses the same rules as the quote (`QuoteIn`). Today the test is almost free. It becomes valuable when someone gives buying its own form and forgets the rule.

**4.** Two policies, so the customer pays twice. Claims are protected by an `Idempotency-Key`, but purchases are not. The page blocks a double click, but it cannot block a retry on the network. Two purchases can also be wanted: two cars, for example. So report a **missing requirement** and ask: "How do we tell a retry from a second purchase?"
