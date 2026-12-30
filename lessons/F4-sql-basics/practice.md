# F4 practice

## Set up (must do)
Start the app (see F1), then create some data. Save this as `tests/practice/f4_seed.py`. It uses your `login` function from F3.
```python
# file: tests/practice/f4_seed.py
import requests

from f3_by_hand import BASE_URL, login

customer1, customer2, adjuster = login("customer1"), login("customer2"), login("adjuster1")


def submit(headers, policy_id, amount, reason):
    body = {"policy_id": policy_id, "amount": amount, "reason": reason}
    return requests.post(f"{BASE_URL}/claims", json=body, headers=headers).json()["id"]


windscreen = submit(customer1, 1, 1200, "Windscreen")
bumper = submit(customer1, 1, 300, "Bumper")
submit(customer1, 1, 300, "Bumper")
flood = submit(customer2, 3, 9000, "Flood")
requests.post(f"{BASE_URL}/claims/{windscreen}/approve", headers=adjuster)
requests.post(f"{BASE_URL}/claims/{flood}/reject", headers=adjuster)
print("Done")
```
```powershell
.venv\Scripts\python tests/practice/f4_seed.py
```

Open a SQL prompt. End each statement with `;` and leave with `.quit`:
```powershell
.venv\Scripts\python -m sqlite3 insurance.db
```

## Queries (must do 1 to 6)
1. All claims of 500 or more, biggest first.
2. All claims that nobody has decided. Try `= NULL` first and see what happens.
3. The number of claims and the total amount for each status.
4. Every claim ID with the **username** of the customer who owns it.
5. All approved or rejected claims with the username of the **adjuster** who decided.
6. Policies that have no claims.
7. Possible duplicates: the same policy, amount and reason more than once.
8. For each policy, the total approved amount next to the coverage limit. Include policies with nothing approved.

## Think
1. In query 5, why does `JOIN users` leave out the pending claims?
2. Query 7 finds the two "Bumper" claims. Is that a bug?

## Teach-back
Explain `JOIN` and `LEFT JOIN` using claims and policies.
