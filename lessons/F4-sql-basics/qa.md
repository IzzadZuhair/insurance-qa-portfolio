# F4 questions

**What is the difference between a primary key and a foreign key?**
A primary key identifies a row in its own table. A foreign key points at a row in another table, and the database can refuse a value that points at nothing.

**`JOIN` or `LEFT JOIN`?**
`JOIN` returns only matching rows. `LEFT JOIN` returns all rows from the left table, with NULL where there is no match. Use it to find what is missing.

**`WHERE` or `HAVING`?**
`WHERE` filters rows before grouping. `HAVING` filters groups afterwards.

**How do you find duplicates?**
`GROUP BY` the columns that should be unique together, then `HAVING COUNT(*) > 1`.

**Why does `= NULL` not work?**
NULL means unknown, and a comparison with unknown is never true. Use `IS NULL`.

## Explain it to a junior
Use two lists on paper: policies and claims. `JOIN`: draw lines between them and read out only the pairs. `LEFT JOIN`: read out every policy, and say "nothing" when it has no line.
