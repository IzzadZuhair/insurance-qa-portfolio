# 04 questions

**Why check the database if the API test passes?**
The response shows what the system says it did. The row shows what it did. They can differ: wrong value stored, duplicate rows, or a refused request that left data behind.

**What do you check after a failed request?**
That nothing changed: no new row, and existing rows are the same as before.

**What is a transaction?**
A group of changes that succeed or fail together. If one step fails, a rollback cancels the rest.

**What is SQL injection, and how do you prevent it?**
Input that is joined into the SQL text and changes what it does. Pass values as parameters.

**How would you check data after a migration?**
Compare row counts and totals between old and new, look for orphans and duplicates, run the invariants, and compare a sample row by row.

**What are the risks of testing with SQLite when production uses PostgreSQL?**
Types, locking and constraint behaviour differ, so a bug may appear on only one of them. Here CI runs the tests on both.

**When is checking the database a bad idea?**
When the test only cares about behaviour the API already shows. Tests tied to tables break when the tables are reorganised. Use it where stored data is the risk.

## Explain it to a junior
You hand in a form, and the clerk says "saved". You trust the clerk, but for a RM 5000 claim you open the filing cabinet: is it there, once, in the right folder, with the right amount?
