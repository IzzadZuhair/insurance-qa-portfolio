# F4: SQL basics

**After this lesson you can** find any claim in the database, count and group claims, and join tables.

## Tables
A **table** is like a spreadsheet with strict columns. One **row** is one thing.

```
users                      policies                              claims
id  username    role       id  owner_id  coverage_limit  status  id  policy_id  amount  status   decided_by
1   customer1   customer   1   1         5000            ACTIVE  7   1          1200    PENDING  NULL
3   adjuster1   adjuster   3   2         10000           ACTIVE  8   3          90      APPROVED 3
```

- **Primary key** (`id`): identifies one row and never repeats.
- **Foreign key** (`claims.policy_id`): points at a row in another table. Claim 7 belongs to policy 1, which belongs to user 1.

## Reading
```sql
SELECT id, amount, status        -- which columns
FROM claims                      -- which table
WHERE status = 'PENDING'         -- which rows
  AND amount > 500
ORDER BY amount DESC             -- biggest first
LIMIT 5;
```
Text goes in single quotes. SQL uses one `=` to compare.

## NULL means "no value"
A pending claim has no `decided_by`. NULL is not equal to anything, not even to NULL:
```sql
WHERE decided_by = NULL      -- wrong: never finds a row
WHERE decided_by IS NULL     -- right
```

## Counting and grouping
```sql
SELECT status, COUNT(*) AS how_many, SUM(amount) AS total
FROM claims
GROUP BY status;
```
`GROUP BY status` makes one result row for each status. To filter the groups, use `HAVING COUNT(*) > 1` after `GROUP BY`; `WHERE` filters rows before they are grouped.

## Joining
The claim has the policy number, not the owner's name. A **join** follows the foreign keys:
```sql
SELECT c.id, c.amount, u.username
FROM claims c
JOIN policies p ON p.id = c.policy_id
JOIN users u    ON u.id = p.owner_id;
```
`c`, `p` and `u` are short names for the tables.

- `JOIN` keeps only rows with a match on both sides.
- `LEFT JOIN` keeps every row from the left table and fills in NULL where nothing matches. So it can find what is **missing**:
```sql
SELECT p.id
FROM policies p
LEFT JOIN claims c ON c.policy_id = p.id
WHERE c.id IS NULL;          -- policies that have no claims
```

## Changing data
`INSERT`, `UPDATE` and `DELETE` change rows. An `UPDATE` or `DELETE` without `WHERE` changes **every** row. Good habit: run a `SELECT` with the same `WHERE` first. On a shared test database, testers normally only read.

Next: `practice.md`.
