# F3 answers

**1.** The `Authorization` header is missing. The docs page never sends a header with that name from an ordinary input box; the app would have to declare its login method in a special way (a "security scheme"). The API is right to answer 401. The lesson: when a result surprises you, check **what was really sent** before you blame the server. From here on, use Python.

**2.** a 401, b 201, c 422, d 404, e 403, f 200, g 409, h 422, i 405, j 403.

- **h** is 422, not 404: `abc` is not a whole number, so the server never looks for a claim.
- **i** is 405, "method not allowed": the address exists, but not with DELETE.

**3.**
```python
# file: tests/practice/f3_by_hand.py
import os

import requests

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")


def login(username):
    response = requests.post(
        f"{BASE_URL}/auth/login", json={"username": username, "password": "pass123"}
    )
    response.raise_for_status()
    return {"Authorization": f"Bearer {response.json()['token']}"}


def claim(amount=100, policy_id=1):
    return {"policy_id": policy_id, "amount": amount, "reason": "by hand"}


if __name__ == "__main__":
    customer = login("customer1")
    adjuster = login("adjuster1")
    claims = f"{BASE_URL}/claims"

    print("a", requests.get(claims).status_code)
    created = requests.post(claims, json=claim(), headers=customer)
    print("b", created.status_code)
    print("c", requests.post(claims, json=claim(amount=5001), headers=customer).status_code)
    print("d", requests.post(claims, json=claim(policy_id=3), headers=customer).status_code)

    approve = f"{claims}/{created.json()['id']}/approve"
    print("e", requests.post(approve, headers=customer).status_code)
    print("f", requests.post(approve, headers=adjuster).status_code)
    print("g", requests.post(approve, headers=adjuster).status_code)

    print("h", requests.get(f"{claims}/abc", headers=adjuster).status_code)
    print("i", requests.delete(f"{claims}/1", headers=customer).status_code)
    print("j", requests.post(claims, json={}, headers=adjuster).status_code)
```
`if __name__ == "__main__":` means "only when this file is run directly, not when it is imported".

**4.**
1. The role: 403. There is no reason to describe the correct body to someone who may not use the endpoint.
2. Only b and f. (The logins also create tokens in the server's memory, but nothing in the database.)
