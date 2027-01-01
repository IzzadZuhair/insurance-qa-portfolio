# Insurance claims QA portfolio

A small insurance claims system and a test automation framework around it. A customer gets a quote, buys a policy and submits claims; an adjuster approves, rejects and pays them. Claims can be searched and have notes and a history. The app is deliberately small: the point is the testing.

**Status:** API, web, database, CI and performance tests are done. The AI triage agent and mobile are planned.

## Test strategy
Risk-based. The highest risks are duplicate payouts, conflicting decisions and bad data, so the suite concentrates on idempotency, concurrency and database validation. See [docs/test-plan.md](docs/test-plan.md).

## Coverage
| Layer | Tool | Status | Where |
| --- | --- | --- | --- |
| API | pytest, requests | Done | `tests/api` |
| Idempotency and concurrency | pytest, threads | Done | `tests/api/test_idempotency.py`, `test_concurrency.py` |
| Database | pytest, SQLAlchemy | Done | `tests/db` |
| Web UI | Playwright for Python | Done | `tests/web` |
| End to end | Playwright, requests, SQL | Done | `tests/e2e` |
| CI | GitHub Actions | Done | `.github/workflows/ci.yml` |
| Performance (baseline, load, stress, spike, soak) | JMeter | Done | `tests/performance`, [results](docs/performance-report.md) |
| AI failure triage | Claude API | Planned (week 6) | `agent/` |
| Mobile | Appium on a real phone | Planned (phase 2) | |

Tests are tagged `smoke`, `sanity` and `regression`: `pytest -m smoke` takes a few seconds. See the [coverage matrix](docs/test-cases/coverage-matrix.md) and the [feature guide](docs/test-cases/feature-guide.md), which lists what is commonly missed and what is not covered yet.

Every test is linked to a test case ID (`@pytest.mark.tc("TC-API-001")`). The list is in [docs/test-cases/test-cases.csv](docs/test-cases/test-cases.csv).

## Planted bugs
Start the API with `PLANTED_BUGS=1` and five defects appear, such as an amount limit that is too generous and a race in approve and reject. The API tests must fail in that mode, and CI checks that they do. See [docs/bugs](docs/bugs/README.md).

## Performance tests
`python tools/run_load_test.py quick` starts the app, runs JMeter against it, compares the numbers with the limits and checks the database. They found two real defects that the functional tests could not see: on SQLite the app stops answering at about 200 readers, and it stays down after the crowd has left ([PERF-1 and PERF-2](docs/bugs/README.md)). Setup and the list of tests: [tests/performance](tests/performance/README.md).

## Quick start (Windows, macOS, Linux)
Requires Python 3.11 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium     # only needed for the web tests

pytest tests/api tests/db       # API and database tests (no browser needed)
pytest tests/web --headed       # watch the browser tests
pytest                          # everything
```

The test session starts the API by itself on a free port and uses a throwaway SQLite database, so there is nothing else to run.

Run the app by hand and open the UI:

```bash
python tools/run_app.py         # add --bugs for the build with planted bugs
# open http://127.0.0.1:8000  (customer1 / pass123, adjuster1 / pass123)
# API docs: http://127.0.0.1:8000/docs
```

Click **Tester tools** in the top bar to see locators, API requests and database rows next to the page. The database view needs no login, so it is on only with `tools/run_app.py` (it sets `TESTER_TOOLS=1`). Never switch it on for a real system.

If you have an `insurance.db` from an older version, delete it: the tables have changed.

Optional settings:

| Variable | Effect |
| --- | --- |
| `TEST_DATABASE_URL` | Run the tests against PostgreSQL (see `docker-compose.yml`) |
| `BASE_URL` | Test an API that is already running |
| `PLANTED_BUGS=1` | Switch on the deliberate defects |
| `TESTER_TOOLS=1` | Show database tables in the browser (learning only) |

## Low-memory laptop tips
- Skip Docker; SQLite is the default.
- Run `pytest tests/api tests/db` first, and the browser tests on their own.
- Let GitHub Actions run the full set, including PostgreSQL.

## Reports
`reports/report.html`, `reports/junit.xml` and `reports/traceability.csv` are written on each run (CI uploads them as artifacts).

## Repo layout
```
app/api        FastAPI service (models, database, endpoints)
app/web        Plain HTML and JavaScript UI
tests/         api, db, web, e2e, performance
docs/          test plan, test cases, bugs, progress log
lessons/       lesson index and study material
tools/         helper scripts
.github/       CI and performance workflows
```
