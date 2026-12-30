# F4 answers

```sql
-- 1
SELECT id, amount, reason FROM claims WHERE amount >= 500 ORDER BY amount DESC;

-- 2
SELECT id, amount FROM claims WHERE decided_by IS NULL;

-- 3
SELECT status, COUNT(*), SUM(amount) FROM claims GROUP BY status;

-- 4
SELECT c.id, u.username
FROM claims c
JOIN policies p ON p.id = c.policy_id
JOIN users u ON u.id = p.owner_id;

-- 5
SELECT c.id, c.status, u.username
FROM claims c
JOIN users u ON u.id = c.decided_by;

-- 6
SELECT p.id, p.product
FROM policies p
LEFT JOIN claims c ON c.policy_id = p.id
WHERE c.id IS NULL;

-- 7
SELECT policy_id, amount, reason, COUNT(*)
FROM claims
GROUP BY policy_id, amount, reason
HAVING COUNT(*) > 1;

-- 8
SELECT p.id, p.coverage_limit, COALESCE(SUM(c.amount), 0) AS approved
FROM policies p
LEFT JOIN claims c ON c.policy_id = p.id AND c.status = 'APPROVED'
GROUP BY p.id, p.coverage_limit;
```

In 2, `= NULL` returns nothing and gives no error. That makes it dangerous in a test: a check for "no bad rows" would always pass.

In 6, you should see policy 2 (Travel), which is expired.

In 8, the status test must be in the `ON` part. In `WHERE`, it would remove the policies with no approved claims. `COALESCE(x, 0)` means "x, or 0 if x is NULL".

**Think**
1. A pending claim has NULL in `decided_by`, which matches no user, so an inner join drops it.
2. Not by itself. The seed script sent two requests without an idempotency key, and a customer may really have two equal claims. The query finds rows worth **investigating**. A bug would be two claims from one click.
