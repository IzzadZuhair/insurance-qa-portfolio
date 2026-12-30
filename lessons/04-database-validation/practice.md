# 04 practice

Work in `tests/practice/test_04_db.py`.

## 1. API against database (must do)
Submit a claim with spaces around the reason: `"  Broken mirror <unique id>  "`. Check with SQL what was stored. Is it what the API returned?

## 2. A refused action changes nothing (must do)
Approve a claim and read its row. Then try to reject it (409), and read the row again. The two rows must be equal.

## 3. Database rules nobody tests yet (must do)
Read `app/api/models.py`. The main suite tests the constraints on claims and idempotency records. Write tests for:
- a policy with a coverage limit of 0
- a user with the role `manager`
- a second user called `customer1`

Which error do you expect? How do you know that the insert failed for the right reason?

## 4. Health check (must do)
Write one parametrized test. Each case is a query that counts bad rows, and the expected result is 0:
- decided claims without an adjuster
- pending claims that have an adjuster
- claims above their policy's coverage limit
- claims decided by someone who is not an adjuster

A health check on an empty table proves nothing. What should the test do first?

## 5. Two connections, two answers
Start the app once so that `insurance.db` exists, then stop it. In the SQL prompt (`.venv\Scripts\python -m sqlite3 insurance.db`):
```sql
INSERT INTO claims (policy_id, amount, reason, status, created_at)
VALUES (999, 100, 'orphan', 'PENDING', '2026-01-01 00:00:00');
```
The main suite proves that the database refuses this, but here it works. Why? Clean up with `DELETE FROM claims WHERE reason = 'orphan';`.

## 6. Think
The database accepts a claim above the coverage limit if you insert it directly. Should it have a constraint for that?

## Teach-back
A junior says: "The API returned 201, so the data is saved." Explain what else you check and why.
