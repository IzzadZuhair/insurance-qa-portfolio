# 04: Database validation

**After this lesson you can** prove what was really stored, test the database's own rules, and write checks that find corrupt data.

Needs F4 and F5.

## Why look in the database?
The API says `201`. That is a claim made by the system about itself. The row in the database is the evidence. Looking there can show:
- data saved differently from what was shown
- a refused request that still left a row behind
- one click that made two rows
- links that point at nothing

## The four kinds of check
**1. Did the write happen correctly?** Act through the API, then read with SQL:
```python
row = db.execute(
    "SELECT policy_id, amount, status, decided_by FROM claims WHERE id = :i",
    {"i": response.json()["id"]},
).first()
assert tuple(row) == (1, 777, "PENDING", None)
```

**2. Did nothing happen when nothing should?** After a 422 or a 409, check that no row was added or changed.

**3. Does the database refuse bad data by itself?** Skip the API and insert directly. The rules are in `app/api/models.py`:

| Constraint | Protects |
| --- | --- |
| `CheckConstraint("amount > 0")` | allowed values |
| `ForeignKey("policies.id")` | every claim has a real policy |
| `UniqueConstraint("key", "user_id")` | no duplicates |
| `nullable=False` | the value must be present |

**4. Is the data as a whole healthy?** An **invariant** is something that must always be true, such as "every decided claim has an adjuster". Write a query that counts the rows that break it, and expect 0.

## The `db` fixture
`db` in `tests/conftest.py` connects to the same temporary database as the API. `db.execute(sql, params)` returns a result with `.all()`, `.first()` and `.scalar()` (one single value).

**Always pass values as parameters** (`:i`), never by building the SQL with an f-string. Text joined into SQL can change the meaning of the statement. That is **SQL injection**, a serious security hole, and the same habit keeps quotes from breaking your tests.

## Transactions
A **transaction** is a group of changes that all happen or none do. `commit` keeps them; `rollback` cancels them.
```python
with db.engine.begin() as connection:    # commits at the end, or rolls back on an error
    connection.execute(...)
```
This is why the constraint tests leave no mess: the insert fails, and the transaction is rolled back.

## Atomic updates
Look at `decide` in `app/api/main.py`:
```sql
UPDATE claims SET status = 'APPROVED' WHERE id = 7 AND status = 'PENDING'
```
The check and the change are one step. If two adjusters click together, the first one changes the row; the second finds no pending row and gets 409. The planted bug checks first and writes later, which leaves a gap. Lesson 01 covers this fully.

## SQLite here, PostgreSQL in CI
SQLite needs no installation. Real systems often use PostgreSQL, so CI runs the same tests on both. They differ. For example, SQLite only enforces foreign keys if **each connection** switches that on; see `make_engine` in `app/api/db.py`.

Next: `practice.md`.
