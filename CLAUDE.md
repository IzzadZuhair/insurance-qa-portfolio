# Project guide for Claude Code

## Goal
Insurance claims system used as the system under test, to build a QA automation portfolio.
Phase 1 (now): API, web, database, CI. Phase 2: performance (JMeter), AI triage agent, then mobile (Expo + Appium on a real phone).

## Stack
- Backend: FastAPI, SQLAlchemy 2, SQLite by default, PostgreSQL optional (`DATABASE_URL` / `TEST_DATABASE_URL`)
- Web UI: plain HTML and JavaScript in `app/web` (no build step), uses `data-testid` attributes
- Tests: pytest + requests (API, DB), Playwright for Python (web)
- CI: GitHub Actions in `.github/workflows/ci.yml`

## Conventions
- Every test has `@pytest.mark.tc("TC-XXX-NNN")`; IDs are unique per test function. `reports/traceability.csv` is written on each run.
- Each test creates its own data (fixtures such as `new_claim_id`); tests never depend on each other.
- Assert the rule, not the winner, in concurrency tests. Check the database as well as the response.
- Locators: `get_by_test_id` first. Keep locators inside page objects in `tests/web/pages.py`.
- `PLANTED_BUGS=1` switches on deliberate defects in the API. With it set, the API tests must fail; CI checks this.

## Commands
- Run all: `pytest`
- API and DB only: `pytest tests/api tests/db`
- Web only: `pytest tests/web --headed`
- Against Postgres: set `TEST_DATABASE_URL`, then `pytest tests/api tests/db`
- Against the buggy build: set `PLANTED_BUGS=1`, then `pytest tests/api`

## Rules for the AI agent (phase 2)
Suggestions only: no auto-merge, edit only files under `tests/`, never weaken an assertion, a human approves every change.
