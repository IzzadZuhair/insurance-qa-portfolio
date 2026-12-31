# 01 questions

> Draft written from the tests. Reword it, or replace it with the Q&A in your study plan.

**What does idempotent mean?**
Doing an operation twice has the same effect as doing it once. `GET`, `PUT` and `DELETE` are idempotent by design; `POST` usually is not.

**How do you make `POST` safe to retry?**
The client sends an idempotency key, a unique value per intended action, and reuses it on every retry. The server saves the key with its response, and sends the saved response back if the key comes again.

**Why not simply refuse a second claim with the same content?**
Two identical claims can both be real: two windscreens broken in one month. Content does not tell a retry from a new request. Only the client knows, so the client sends the key. TC-IDEM-004 checks this.

**What should happen if the same key arrives with a different body?**
Refuse it (here, `422`). Replaying the first answer would hide a bug in the client, and creating a claim would break the promise of the key.

**Why is the key scoped to one user?**
Otherwise one user could block or replay another user's request by guessing or reusing their key. The database enforces it with a unique constraint on key and user.

**What is a race condition?**
A bug whose result depends on the timing of two requests. The usual shape is check, then act: both requests pass the check before either one acts.

**How do you fix one?**
Make the check and the change one atomic step: a conditional `UPDATE ... WHERE status = 'PENDING'`, a unique constraint, or a lock. Let the database decide, not the application code.

**How do you test for a race?**
Fire the requests at the same instant (a barrier), assert the rule rather than which request wins, repeat many times on fresh data, and check the database afterwards.

**Your race test passes. Are you sure there is no race?**
No. A passing race test only lowers the odds. You gain confidence by repeating it, by checking it fails against a known bug (here `PLANTED_BUGS=1`), and by reading the code for check-then-act.

**A race test fails once in fifty runs. Is it flaky?**
Probably not. A test that fails rarely under concurrency has usually found a real race. Investigate before you add a retry or mark it flaky.

**Where else do these problems show up in insurance?**
Double payment of a claim, two people changing one policy, a premium charged twice when a payment page is refreshed, and a batch job that runs twice after a restart.

## Explain it to a junior
**Idempotency:** pressing the lift button five times still calls one lift. A claim should work the same way when the app sends it again, and the key is how the system knows it is the same press.

**Race:** two people book the last seat on a flight at the same moment. If the system checks "is it free?" and then books in two steps, both get the seat. Checking and booking must be one step.
