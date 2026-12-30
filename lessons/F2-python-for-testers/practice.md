# F2 practice

## Set up (must do)
Create `tests/practice/f2_python.py` and leave it empty for now. Create `tests/practice/test_f2.py` with this content. These are the checks for your code, so you do not need to understand every line yet.

```python
# file: tests/practice/test_f2.py
from tests.practice.f2_python import ClaimBook, approve_url, find_claim, ids_above, total_for

CLAIMS = [
    {"id": 1, "amount": 100, "status": "PENDING"},
    {"id": 2, "amount": 900, "status": "APPROVED"},
    {"id": 3, "amount": 500, "status": "PENDING"},
]


def test_approve_url():
    assert approve_url("http://x", 7) == "http://x/claims/7/approve"


def test_ids_above():
    assert ids_above(CLAIMS, 100) == [2, 3]
    assert ids_above([], 100) == []


def test_total_for():
    assert total_for(CLAIMS, "PENDING") == 600
    assert total_for(CLAIMS, "REJECTED") == 0


def test_find_claim():
    assert find_claim(CLAIMS, 2)["amount"] == 900
    assert find_claim(CLAIMS, 99) is None


def test_claim_book():
    book = ClaimBook()
    first = book.add(100)
    second = book.add(250)
    assert first["id"] == 1
    assert second == {"id": 2, "amount": 250, "status": "PENDING"}
    assert len(book.claims) == 2
```

Run it often:
```powershell
.venv\Scripts\python -m pytest tests/practice/test_f2.py
```
The first run fails with an `ImportError`. Read the message: what is it asking for?

## 1. Write the functions (must do)
In `f2_python.py`, write these one at a time:
1. `approve_url(base_url, claim_id)` returns the address for approving a claim.
2. `ids_above(claims, amount)` returns the IDs of claims whose amount is **more than** `amount`. Write it as a normal loop first, then as a comprehension.
3. `total_for(claims, status)` returns the sum of the amounts with that status.
4. `find_claim(claims, claim_id)` returns the matching claim, or `None`.

While some functions are missing, import only the ones you have written.

## 2. Write a class (must do)
`ClaimBook` starts with an empty list called `claims`. `add(amount)` creates a dict with the next ID and the status `PENDING`, stores it and returns it.

## 3. Break it (must do)
Make each mistake, run, read the error from the bottom, then fix it:
1. Change `return` to `print` in `total_for`.
2. Misspell `"amount"` as `"amout"`.
3. Change `>` to `>=` in `ids_above`. Which claim gives the mistake away?

## 4. Read real code
Open `tests/api/test_auth.py`. Say aloud what each line of the first test does. Then find a dict, an f-string, a decorator and a list comprehension anywhere in `tests/api`.

## Teach-back
Explain the difference between `return` and `print` to someone who has never coded, using your mistake from exercise 3.
