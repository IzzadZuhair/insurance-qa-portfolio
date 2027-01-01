# Bugs

Record each defect as a GitHub Issue with the label `bug`, and summarise it here.

## Planted defects (`PLANTED_BUGS=1`)
| ID | Defect | Caught by |
| --- | --- | --- |
| PB-1 | Claims up to 1000 above the coverage limit are accepted | TC-API-013 |
| PB-2 | Approve and reject are not atomic, so two decisions on one claim can both succeed | TC-CON-001, TC-CON-002 |
| PB-3 | A customer aged exactly 60 pays the price of a 59-year-old | TC-POL-003 |
| PB-4 | A customer can read the notes on another customer's claim | TC-NOTE-002 |
| PB-5 | The dashboard counts pending claims as approved money | TC-DASH-001 |

To see them in the browser: `python tools/run_app.py --bugs`.

## Defects found by the performance tests
These are real, not planted, and **open**. Evidence: [performance report](../performance-report.md).

### PERF-1: with about 200 readers on SQLite the app stops answering
- **Environment:** normal build, SQLite, 2,000 claims. PostgreSQL passed the same test.
- **Steps:** `python tools/run_load_test.py load-read`
- **Expected:** p95 at most 500 ms, at most 1% errors
- **Actual:** after about 30 seconds every request times out
- **Cause:** `GET /dashboard` (`app/api/dashboard.py`) loads every claim into Python to count and add them. With many requests at once, 40 threads do this together and slow each other down. It gets worse with every new claim.
- **Suggested fix:** let the database do it with `COUNT` and `SUM`. Tried in a copy: 0% errors.
- **Severity:** high

### PERF-2: after an overload the app does not recover
- **Environment:** normal build, SQLite
- **Steps:** `python tools/run_load_test.py spike`
- **Expected:** back within the limits after the extra users leave
- **Actual:** 100% errors until the end of the run, with only 20 users left. The log shows `QueuePool limit of size 5 overflow 10 reached`.
- **Cause:** the app has 40 worker threads but at most 15 database connections (`app/api/db.py`). Requests that hold a connection wait for a thread, and the threads wait for a connection.
- **Suggested fix:** more connections, or a limit on how many requests run at once. Tried in a copy without a limit on connections: the app recovered. For PostgreSQL choose a number below its own maximum (100 by default).
- **Severity:** high

## Bug report template
- **Title:** short and specific
- **Environment:** build, database, browser
- **Steps to reproduce:** numbered, with data
- **Expected result:**
- **Actual result:**
- **Evidence:** log, screenshot, trace, failing test ID
- **Severity and priority:**
