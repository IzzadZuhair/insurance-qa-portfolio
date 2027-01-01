# Project guide for Claude Code

## Goal
Insurance claims system used as the system under test, to build a QA automation portfolio.
Done: API, web, database, CI, performance (JMeter). Next: AI triage agent, then mobile (Expo + Appium on a real phone).

## Stack
- Backend: FastAPI, SQLAlchemy 2, SQLite by default, PostgreSQL optional (`DATABASE_URL` / `TEST_DATABASE_URL`)
- Web UI: plain HTML and JavaScript in `app/web` (no build step), uses `data-testid` attributes
- Tests: pytest + requests (API, DB), Playwright for Python (web)
- Performance: JMeter plans in `tests/performance`, run by `tools/run_load_test.py`
- CI: GitHub Actions in `.github/workflows/ci.yml`; `performance.yml` runs by hand, and on pull requests that change the performance files

## Conventions
- Every test has `@pytest.mark.tc("TC-XXX-NNN")`; IDs are unique per test function. `reports/traceability.csv` is written on each run.
- Every numbered test also has the `regression` tag (`pytestmark` at the top of the file). Add `smoke` only for the main path (about ten tests in total) and `sanity` for the main rules of a feature.
- New IDs: `TC-<FEATURE>-001` API, `-101` database, `-201` web. After adding tests run `python tools/export_test_cases.py` and update `docs/test-cases/feature-guide.md`.
- `tests/e2e` holds a few whole journeys that check UI, API and database together. Test rules and limits in `tests/api` instead.
- One file per feature in `app/api`. Keep code simple enough for a beginner; comments say why.
- Each test creates its own data (fixtures such as `new_claim_id`); tests never depend on each other.
- Assert the rule, not the winner, in concurrency tests. Check the database as well as the response.
- Locators: `get_by_test_id` first. Keep locators inside page objects in `tests/web/pages.py`.
- `PLANTED_BUGS=1` switches on deliberate defects in the API. With it set, the API tests must fail; CI checks this.

## Commands
- Run all: `pytest`
- By tag: `pytest -m smoke`, `pytest -m sanity`, `pytest -m regression`
- Run the app with the tester tools: `python tools/run_app.py` (`--bugs` for the planted bugs)
- API and DB only: `pytest tests/api tests/db`
- Web only: `pytest tests/web --headed`
- Against Postgres: set `TEST_DATABASE_URL`, then `pytest tests/api tests/db`
- Against the buggy build: set `PLANTED_BUGS=1`, then `pytest tests/api`
- Performance: `python tools/run_load_test.py quick` (needs Java and `JMETER_HOME`; one test at a time)

## Learning
The owner is learning with this repo. `/coach` (`.claude/skills/coach`) runs the course in `lessons/`; progress is in `lessons/progress.md`. `/senior-tester` (`.claude/skills/senior-tester`) walks through the test cases of a feature. Practice code lives in `tests/practice/`, where test case IDs are not required, and CI does not run it by default. Do not solve a lesson exercise for the owner unless they ask for the answer.

## Rules for the AI agent (phase 2)
Suggestions only: no auto-merge, edit only files under `tests/`, never weaken an assertion, a human approves every change.
