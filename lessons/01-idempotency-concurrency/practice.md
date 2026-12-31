# 01 practice

> Draft written from the tests. Reword it, or replace it with the exercises in your study plan.

Work in `tests/practice/test_01_idem_race.py`. The main suite already covers the cases in the lesson's table, so these exercises test new ground.

## 1. What does a replay send back? (must do)
Submit a claim with a key. Approve it as the adjuster. Then send the same request with the same key again.

Before you run it, write down what you expect: the claim as it is now (`APPROVED`), or as it was when it was created (`PENDING`)? Then write a test that checks the replay's status code, its `Idempotent-Replay` header, its `status` field, and what `GET /claims/{id}` says.

Is the answer you got a defect or by design?

## 2. A business-rule refusal does not use up the key (must do)
TC-IDEM-008 shows that a validation error (amount `-5`) leaves the key free. Does the same hold for a **business rule**? Send a claim on policy 2 (expired) with a key. Then send a correct claim on policy 1 with the same key. Check both status codes, the refusal's reason, and the row count.

## 3. Rejects at the same time (must do)
The suite fires five approvals at one claim. Write the same for five **rejections**, using `fire_together` from `tests/api/test_concurrency.py` (import it or copy it). Assert the status codes, and then look in `claim_events`: how many `REJECTED` lines should the claim have?

## 4. Watch a race test go blind
Run your test from exercise 3 with `PLANTED_BUGS=1`. It should fail. Now remove the barrier from your copy of `fire_together` (just call each function in the pool) and run it ten times with the bugs on. How often does it still fail? What does that tell you about race tests written without a barrier?

## 5. Think
Read `create_claim` again. The key record is committed **before** the claim is inserted, and its response is filled in **after**. What happens to a key if the server crashes between those two steps? What would a customer retrying with that key see, and for how long? Is this a defect? How would you test it?

## Teach-back
A junior says: "I ran the approve-and-reject test and it passed, so there's no race." Explain what is wrong with that, using the barrier and the twenty attempts.
