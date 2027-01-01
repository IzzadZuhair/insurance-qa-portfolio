# Performance report: 1 January 2027

**Result:** the app handles 100 customers submitting claims. On SQLite it stops working when about 200 adjusters read at the same time, and it does not recover when they leave. Two defects explain this (PERF-1 and PERF-2 in [bugs](bugs/README.md)). They are not fixed yet. On PostgreSQL the same read test passed.

## Limits, set before the first run
p95 at most 500 ms for each kind of request, at most 1% errors, and every confirmed claim is in the database.

## Results on SQLite
| Test | Users | Requests | Per second | Worst p95 | Errors | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `baseline` | 2 | 62 | 1 | 13 ms | 0% | pass |
| `load-submit` | 100 | 14,248 | 50 | 17 ms | 0% | pass |
| `load-read` | 200 | 2,366 | 9 | over 10 s | about 74% | **fail** |
| `stress` | 0 to 400 | 3,986 | 40 at best | over 10 s | 76% | out of limits between 102 and 184 users |
| `spike` | 20, 220, 20 | 1,234 | 10 before, 1 after | over 10 s | 100% at the end | **fail, no recovery** |
| `soak` | 30 | 8,901 | 15 | 23 ms | 0% | pass |
| `race` | 20 | 400 decisions | | | 0 wrong | pass; fails on the build with planted bugs, as it should |

"Per second" is the steady rate. "Worst p95" is the slowest kind of request; `baseline` and `soak` leave out the few logins. An answer is cut off after 10 seconds, so "over 10 s" means that the user got nothing.

Two things to notice:
- **No confirmed claim was lost**, in any test. But in the `stress` run 210 claims were confirmed and 218 were saved: for 8 claims the customer saw an error although the claim was stored. This is why the app needs idempotency keys: a retry with the same key does not create a second claim.
- In the `soak` run p95 rose from 11 to 15 ms while about 3,000 claims were added. That is small, and it fits PERF-1: the dashboard gets slower with every claim.

## Finding the cause
During the collapse, all 40 worker threads of the server were inside the dashboard query, and `server.log` was full of `QueuePool limit of size 5 overflow 10 reached`. So there were two suspects. Each was changed alone in a trial copy of the app, and the same tests were repeated:

| Version | `load-read`, 200 users | `spike`, at the end |
| --- | --- | --- |
| the app as it is | 9 per second, 100% errors after the first 30 s | 100% errors |
| more connections only | 9 per second, 100% errors after about a minute | recovers: p95 11 ms, 0% errors |
| dashboard adds up in SQL only | **100 per second, p95 about 20 ms, 0% errors** | not run |
| both | 100 per second, p95 about 20 ms, 0% errors | never leaves the limits |
| the app as it is, on PostgreSQL | 100 per second, p95 about 25 ms, 0% errors | not run |

- The **dashboard** causes the collapse (PERF-1).
- The **small connection pool** is why the app stays down afterwards (PERF-2).
- With both changes, `stress` stayed within the limits until all 400 users were active, at about 165 requests per second.

## What these numbers do not tell you
- JMeter, the app and the database shared one cloud machine (4 processors, 15 GB memory, Python 3.13). Use the numbers to compare versions, not to predict production.
- Each test ran once. The freeze showed up in every SQLite run of 200 or more users on the unchanged app (`stress` twice, `spike`, `load-read`).
- The user numbers and the 2,000 existing claims are assumptions.
- PostgreSQL was tested only with `quick`, `race` and `load-read`. Its breaking point is not known.

Repeat a run: see [tests/performance](../tests/performance/README.md).
