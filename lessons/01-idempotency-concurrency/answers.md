# 01 answers

> Draft written from the tests. This code was written against the app on `main` but has not been run yet: run it, and fix anything that disagrees with the app.

```python
# file: tests/practice/test_01_idem_race.py
import hashlib
import json
import uuid

import requests
from sqlalchemy import text

from tests.api.test_concurrency import fire_together


def submit(base_url, headers, key=None, **overrides):
    payload = {"policy_id": 1, "amount": 300, "reason": f"practice-{uuid.uuid4()}"}
    payload.update(overrides)
    all_headers = {**headers, "Idempotency-Key": key} if key else headers
    return requests.post(f"{base_url}/claims", json=payload, headers=all_headers)


# 1
def test_replay_returns_the_original_response_not_the_current_state(
    base_url, auth_headers, adjuster_headers
):
    key, reason = str(uuid.uuid4()), f"replay-{uuid.uuid4()}"
    first = submit(base_url, auth_headers, key, reason=reason)
    claim_id = first.json()["id"]
    assert requests.post(f"{base_url}/claims/{claim_id}/approve", headers=adjuster_headers).ok

    replay = submit(base_url, auth_headers, key, reason=reason)

    assert replay.status_code == 200
    assert replay.headers.get("Idempotent-Replay") == "true"
    assert replay.json() == first.json()          # the saved answer, word for word
    assert replay.json()["status"] == "PENDING"
    current = requests.get(f"{base_url}/claims/{claim_id}", headers=auth_headers).json()
    assert current["status"] == "APPROVED"


# 2
def test_business_rule_refusal_leaves_the_key_free(base_url, auth_headers, db):
    key, reason = str(uuid.uuid4()), f"expired-{uuid.uuid4()}"

    refused = submit(base_url, auth_headers, key, reason=reason, policy_id=2)
    accepted = submit(base_url, auth_headers, key, reason=reason, policy_id=1)

    assert refused.status_code == 422
    assert "not active" in refused.json()["detail"]
    assert accepted.status_code == 201
    count = db.execute("SELECT COUNT(*) FROM claims WHERE reason = :r", {"r": reason}).scalar()
    assert count == 1


# 3
def test_five_parallel_rejections_only_one_succeeds(
    base_url, adjuster_headers, new_claim_id, db
):
    url = f"{base_url}/claims/{new_claim_id}/reject"

    responses = fire_together([lambda: requests.post(url, headers=adjuster_headers)] * 5)

    assert sorted(r.status_code for r in responses) == [200, 409, 409, 409, 409]
    events = db.execute(
        "SELECT COUNT(*) FROM claim_events WHERE claim_id = :i AND event = 'REJECTED'",
        {"i": new_claim_id},
    ).scalar()
    assert events == 1


# 5: put the database into the "crashed half way" state, then retry
def test_a_key_left_in_progress_blocks_every_retry(base_url, auth_headers, db):
    key = str(uuid.uuid4())
    body = {"policy_id": 1, "amount": 300, "reason": f"crash-{uuid.uuid4()}"}
    # The same hash create_claim makes, so the API sees "same key, same body".
    request_hash = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    with db.engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO idempotency_records (key, user_id, request_hash) "
                "VALUES (:k, 1, :h)"   # user 1 is customer1; no response saved yet
            ),
            {"k": key, "h": request_hash},
        )

    for _ in range(3):
        retry = requests.post(
            f"{base_url}/claims", json=body, headers={**auth_headers, "Idempotency-Key": key}
        )
        assert retry.status_code == 409
```

**1.** `200`, `Idempotent-Replay: true`, and the body says `PENDING`, while `GET` says `APPROVED`. This is by design: a replay repeats the answer to the first request, it does not report the current state. The client should call `GET` if it needs that. Many real APIs work the same way. It is still worth a line in the API documentation, because a client developer could easily assume the opposite.

**2.** `422` "Policy is not active", then `201`, and one row. All the checks in `create_claim` run before the key is saved. If the key had been saved, the second request would get `422` "already used with a different request", because the policy differs. Checking the reason of each refusal is what tells these two apart.

**3.** One `200`, four `409`, and exactly one `REJECTED` line. With `PLANTED_BUGS=1`, several requests get `200` and the claim gets several `REJECTED` lines: the history shows the damage even when the final status looks fine.

**4.** Your numbers depend on your laptop. Two things to notice:
- The planted bug sleeps 50 milliseconds between the check and the write. That gap is far wider than a real bug's, so the test may still fail often without the barrier. Do not let that convince you the barrier is optional.
- A real gap is often a few microseconds. Without a barrier, the threads start one after another, and the second request usually arrives after the first has finished. The test then passes almost every time while the bug is still there. A race test that cannot fail is worse than none, because it looks like evidence.

**5.** The record stays with no response saved. Every retry with that key gets `409` "still in progress", for ever, and no claim exists. The customer's app would keep retrying, or give up; either way the claim is lost unless it starts again with a new key. That is a defect, if a rare one. Two common fixes: save the key and the claim in one transaction, so a crash leaves neither; or treat a record that has been "in progress" for longer than a few minutes as abandoned.

You cannot easily crash a server at the exact line, so the test sets up the state a crash would leave, as above, and checks what the API does next. This is called **fault injection**. The test above records today's behaviour. If you decide it is a defect, write a bug report, change the expectation to what the fix should do, and mark it `xfail` with the report's number until it is fixed.
