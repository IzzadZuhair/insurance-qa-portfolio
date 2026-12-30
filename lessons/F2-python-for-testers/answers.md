# F2 answers

**1 and 2.**
```python
# file: tests/practice/f2_python.py
def approve_url(base_url, claim_id):
    return f"{base_url}/claims/{claim_id}/approve"


def ids_above(claims, amount):
    return [c["id"] for c in claims if c["amount"] > amount]


def total_for(claims, status):
    return sum(c["amount"] for c in claims if c["status"] == status)


def find_claim(claims, claim_id):
    for claim in claims:
        if claim["id"] == claim_id:
            return claim
    return None


class ClaimBook:
    def __init__(self):
        self.claims = []

    def add(self, amount):
        claim = {"id": len(self.claims) + 1, "amount": amount, "status": "PENDING"}
        self.claims.append(claim)
        return claim
```

`ids_above` as a loop:
```python
def ids_above(claims, amount):
    result = []
    for c in claims:
        if c["amount"] > amount:
            result.append(c["id"])
    return result
```

In `find_claim`, `return None` must be **after** the loop. Inside the loop, the function would give up after the first claim.

**3.**
1. The value appears on the screen, but the function gives back `None`, so the test says `assert None == 600`.
2. `KeyError: 'amout'`.
3. Claim 1, with exactly 100. A value sitting right on the edge is what catches a `>` or `>=` mistake. That idea is called **boundary value testing**, and lesson 02 depends on it.

**4.** A dict: `json={"username": ...}`. An f-string: `f"{base_url}/auth/login"`. A decorator: `@pytest.mark.tc(...)`. A list comprehension: `[claim["id"] for claim in response.json()]` in `test_claims.py`.
