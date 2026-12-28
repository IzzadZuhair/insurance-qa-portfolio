# Test plan: insurance claims system

## Scope
A customer submits claims against a policy. An adjuster approves or rejects them.

In scope (phase 1): API, web UI, database, idempotency and concurrency.
Planned: performance (JMeter), AI failure triage, mobile (Appium on a real phone).

## Risks and what covers them
| Risk | Why it matters | Covered by |
| --- | --- | --- |
| Duplicate claim from a retry or double click | Double payout | TC-IDEM-001 to 008, TC-WEB-006 |
| Two adjusters decide the same claim at once | Conflicting final status | TC-CON-001, TC-CON-002 |
| Amount above the coverage limit | Overpayment | TC-API-011, TC-API-013 |
| Customer sees or changes another customer's data | Privacy breach | TC-API-019, TC-API-022, TC-API-023 |
| Wrong role performs an action | Fraud | TC-API-005, TC-API-006, TC-WEB-008 |
| Bad data reaches the database | Corrupt records | TC-DB-002 to 005, TC-DB-007 |

## Test design techniques used
- Boundary values: amount 0, 1, 5000 (limit), 5001; reason length 200 and 201
- Equivalence classes: valid, expired and foreign policy; customer and adjuster roles
- State transitions: PENDING to APPROVED or REJECTED, and no way back
- Error guessing: double submit, parallel requests, reused idempotency key

## Environments
- Local: SQLite, API started by the test session
- CI: GitHub Actions with SQLite (API, DB, web) and PostgreSQL (API, DB)

## Entry and exit criteria
Entry: the API starts and `/health` returns ok.
Exit: all tests pass on the clean build; with `PLANTED_BUGS=1` the API tests fail (the suite detects the defects).

## Test data
Seeded users `customer1`, `customer2`, `adjuster1` (password `pass123`).
Policy 1: customer1, active, limit 5000. Policy 2: customer1, expired. Policy 3: customer2, active, limit 10000.
Each test creates its own claims, so tests do not depend on each other.

## Reporting
`reports/report.html` (pytest-html), `reports/junit.xml`, `reports/traceability.csv`; CI uploads them as artifacts.
