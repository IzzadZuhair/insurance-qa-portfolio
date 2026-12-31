# 01: Idempotency and concurrency

> Draft written from `tests/api/test_idempotency.py`, `tests/api/test_concurrency.py` and `app/api/main.py`, because the original text in the study plan is not in the repo. Reword it, or replace it with your own text.

**After this lesson you can** prove that a retried request does not create a second claim, write a test that makes two requests collide on purpose, and explain why "it passed once" proves nothing for a race.

Needs 02 and 04.

## Two problems that look alike
**Retries.** A customer's phone sends `POST /claims`, the network drops before the answer arrives, and the app sends it again. Did the first one get through? The client cannot know. Without protection, the customer now has two claims for one broken windscreen.

**Races.** Two adjusters open the same claim. One clicks Approve and the other clicks Reject in the same moment. Without protection, both can succeed, and the claim ends up with two decisions.

Retries are the same request arriving twice. Races are different requests arriving together. Both only show up when timing is unlucky, which is why normal tests miss them.

## Idempotency
An operation is **idempotent** if doing it twice has the same effect as doing it once. `GET` and `PUT` are idempotent by design. `POST /claims` is not: every call makes a new claim.

The fix is an **idempotency key**. The client makes up a unique value (a UUID) for each claim it wants to create and sends it in a header. A retry sends the **same** key:
```python
requests.post(f"{base_url}/claims", json=payload,
              headers={**auth_headers, "Idempotency-Key": "5f1c..."})
```

How `create_claim` in `app/api/main.py` handles it:

| Situation | Answer |
| --- | --- |
| New key | creates the claim, saves the key with the response: `201` |
| Same key, same body | sends back the saved response, no new claim: `200` and `Idempotent-Replay: true` |
| Same key, different body | refuses: `422` |
| Same key, first request still running | `409`, try again later |
| No key | no protection: every call is a new claim |

The key is stored in `idempotency_records` with `UniqueConstraint("key", "user_id")`. Two things follow from that line:
- the **database** stops a second record, even when two requests arrive together, so the check cannot be skipped by timing
- a key belongs to **one user**, so customer2 cannot replay or block customer1's request by guessing the key

The body is compared through a hash (`request_hash`), so "same key, different amount" is caught.

## What to test for idempotency
Each test in `test_idempotency.py` answers one question:

| Test | Question |
| --- | --- |
| TC-IDEM-001 | Same key twice: one claim, same ID? |
| TC-IDEM-002 | Does the client learn it was a replay? |
| TC-IDEM-003 | Same key, other amount: refused, and the first claim untouched? |
| TC-IDEM-004 | Different keys: two real claims? |
| TC-IDEM-005 | No key: no deduplication? |
| TC-IDEM-006 | Ten copies at the same time: still one claim? |
| TC-IDEM-007 | Is the key scoped to the user? |
| TC-IDEM-008 | Does a refused request use up the key? |

Notice that every test also counts rows with `count_claims(db, reason)`. The API saying "same ID" is not enough; the database must hold exactly one row. A unique `reason` per test lets the count ignore data from other tests.

## Race conditions
A **race condition** is a bug that depends on which request gets there first. The classic shape is **check, then act**:
```python
# planted bug PB-2 in decide(): two requests can both pass the check
if claim.status != "PENDING":
    raise conflict
time.sleep(0.05)            # any delay here widens the gap
claim.status = "APPROVED"
```
Request A checks: pending. Request B checks: still pending. A writes APPROVED. B writes REJECTED. Both got `200`.

The fix makes the check and the change **one atomic statement**, so the database decides:
```sql
UPDATE claims SET status = 'APPROVED' WHERE id = 7 AND status = 'PENDING'
```
If zero rows changed, someone else was first, and the API answers `409`. Payments use the other common fix: a unique constraint on `claim_id`, so a second payment fails in the database whatever the timing.

## How to test a race
Three habits from `test_concurrency.py`:

**1. Make them really collide.** Threads started in a loop often run one after another. `fire_together` uses a `threading.Barrier`: every thread waits at the barrier, and they are all released at once.

**2. Assert the rule, not the winner.** You cannot know whether approve or reject wins. So check what must be true either way:
```python
assert sorted([approve.status_code, reject.status_code]) == [200, 409]
winner = "APPROVED" if approve.status_code == 200 else "REJECTED"
assert final == winner
```

**3. Try many times.** A race may appear once in fifty runs. TC-CON-001 is parametrized with `range(20)`, a fresh claim each time. A race test that passes once proves little; one that fails even once has found a real bug.

And as always, check the database: TC-CON-003 fires twenty submissions and counts twenty rows.

## Proving the tests work
Run `PLANTED_BUGS=1` and `pytest tests/api/test_concurrency.py`. TC-CON-001 and TC-CON-002 must fail. `tools/check_planted_bugs.py` checks this in CI, so a race test that has gone blind is noticed.

Next: `practice.md`.
