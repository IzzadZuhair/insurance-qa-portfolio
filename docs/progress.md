# Progress log

Add three lines every Friday: what worked, what broke, what is next.

## Week 1
- Worked: repo scaffolded with API, web UI, tests and CI.
- Broke: (fill in)
- Next: run the suite locally, fix anything that fails, push to GitHub and check the first CI run.

## Update: 30 December 2026 (work done 28 and 29 December)

**Summary:** the project grew from a basic claims app into a fuller insurance system, and from 56 to 129 test cases.

### 28 December: first version (commit `b94a5e1`)
- Built the claims API (FastAPI), a small web page and the database (SQLite, PostgreSQL optional).
- Wrote 56 test cases for the API, database and web page, including idempotency and concurrency.
- Set up GitHub Actions and two planted bugs that the tests must catch.

### 29 December: more features, tests and lessons (branch `feature/insurance-features-and-lessons`)
- **App:** added quotes and policies, claim payments, notes, claim history, a dashboard, search with sorting and pages, and logout.
- **Tester tools:** a panel in the web page that shows locators, API requests and database rows. Start it with `python tools/run_app.py`.
- **Tests:** 73 more test cases, three of them end-to-end journeys, plus `smoke`, `sanity` and `regression` tags.
- **Planted bugs:** three more, so five in total.
- **CI:** smoke tests now run first, and the end-to-end tests are included.
- **Documents:** added a coverage matrix and a feature guide; updated the README and test plan.
- **Learning:** wrote 13 lessons, plus the `/coach` and `/senior-tester` skills.

### Checked on 30 December (on my laptop with SQLite, then in CI)
- Full suite: 193 passed, 0 failed. This is more than 129 because some test cases run several times with different data.
- Planted bugs: all five were caught by the expected tests.
- CI on GitHub (pull request #1): all three checks passed, including the API and database tests on PostgreSQL.

### Next
- Start lesson F1 with `/coach`.
- Later: performance tests (JMeter, done on 1 January), AI failure triage, mobile.

## Update: 1 January 2027
- Worked: JMeter performance tests (baseline, load, stress, spike, soak and a decision race), a runner that also checks the database, a GitHub workflow and lesson 05.
- Broke: on SQLite the app stops answering at about 200 readers and does not recover (PERF-1 and PERF-2, open). See [the report](performance-report.md).
- Next: fix both defects and run the same tests again.
