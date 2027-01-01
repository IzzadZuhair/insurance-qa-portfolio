# Test plan: insurance claims system

## Scope
A customer gets a quote, buys a policy and submits claims against it. An adjuster approves or rejects the claims and pays the approved ones. Both can search claims, add notes, and see the history and totals.

In scope: API, web UI, database, idempotency and concurrency, performance (JMeter).
Planned: AI failure triage, mobile (Appium on a real phone).

## Risks and what covers them
| Risk | Why it matters | Covered by |
| --- | --- | --- |
| Duplicate claim from a retry or double click | Double payout | TC-IDEM-001 to 008, TC-WEB-006 |
| Two adjusters decide the same claim at once | Conflicting final status | TC-CON-001, TC-CON-002 |
| Amount above the coverage limit | Overpayment | TC-API-011, TC-API-013 |
| Customer sees or changes another customer's data | Privacy breach | TC-API-019, TC-API-022, TC-API-023 |
| Wrong role performs an action | Fraud | TC-API-005, TC-API-006, TC-WEB-008, TC-PAY-006, TC-POL-010 |
| A claim is paid twice | Money is lost | TC-PAY-004, TC-PAY-005, TC-PAY-103 |
| A claim is paid without approval | Fraud | TC-PAY-002, TC-PAY-003 |
| Notes, history or search show another customer's data | Privacy breach | TC-NOTE-002, TC-HIST-003, TC-SRCH-009 |
| A wrong premium | Every policy is sold at the wrong price | TC-POL-002, TC-POL-003 |
| A token still works after logout | Account abuse | TC-SES-002 |
| Wrong totals | Wrong business decisions | TC-DASH-001, TC-DASH-101 |
| The app is slow or stops when many people use it | No claims can be handled, for example after a flood | `load-read`, `load-submit`, `stress`, `spike`, `soak` |
| A confirmed claim is lost under load | The customer is never paid | the database check in every load test |
| Bad data reaches the database | Corrupt records | TC-DB-002 to 005, TC-DB-007 |

## Test design techniques used
- Boundary values: amount 0, 1, 5000 (limit), 5001; reason length 200 and 201
- Equivalence classes: valid, expired and foreign policy; customer and adjuster roles
- State transitions: PENDING to APPROVED or REJECTED, and no way back; payment only from APPROVED
- Decision table: premium by product and age group
- Before and after comparison: dashboard totals
- Error guessing: double submit, parallel requests, reused idempotency key

## Test sets
| Tag | Purpose | When |
| --- | --- | --- |
| `smoke` | is the build alive? | first step in CI, on every build |
| `sanity` | the main rules of each feature | after a change to that feature |
| `regression` | every numbered test | before a merge or release |

Counts for each feature: `docs/test-cases/coverage-matrix.md`. Known gaps: `docs/test-cases/feature-guide.md`.

## Environments
- Local: SQLite, API started by the test session
- CI: GitHub Actions with SQLite (API, DB, web) and PostgreSQL (API, DB, performance)

## Entry and exit criteria
Entry: the API starts and `/health` returns ok.
Exit: all tests pass on the clean build; with `PLANTED_BUGS=1` the API tests fail (the suite detects the defects).

Performance limits: p95 at most 500 ms for each kind of request, at most 1% errors, and no confirmed claim missing. User numbers are assumptions, because there are no real users to measure.

## Test data
Seeded users `customer1`, `customer2`, `adjuster1` (password `pass123`).
Policy 1: customer1, active, limit 5000. Policy 2: customer1, expired. Policy 3: customer2, active, limit 10000.
Each test creates its own claims, so tests do not depend on each other.

## Reporting
`reports/report.html` (pytest-html), `reports/junit.xml`, `reports/traceability.csv`; CI uploads them as artifacts.
