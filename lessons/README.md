# Lessons

A course from beginner to the point where you can explain API testing, UI automation, database validation and the engineering behind them to someone else. All examples use the claims system in this repo.

## Start
In Claude Code, opened in this folder, type `/coach`. Or start a whole coaching session with:
```powershell
claude --agent qa-coach
```

| Command | What happens |
| --- | --- |
| `/coach` | continue where you stopped |
| `/coach F3` | teach one lesson |
| `/coach quiz` | five questions on what you have learned |
| `/coach review` | review of your code in `tests/practice/` |
| `/coach bug` | find a bug and report it |
| `/coach junior` | the coach plays a junior and you explain |
| `/coach interview` | interview practice |
| `/coach status` | your progress |
| `/senior-tester` | choose a feature and see how a senior tests it |
| `/senior-tester payments` | walk through one feature, with what is commonly missed |
| `/senior-tester tags` | quiz: smoke, sanity or regression? |

## Route
Follow this order. The numbers of the main lessons match the project plan, not the order of study.

| Step | Lesson | You learn | Code it uses |
| --- | --- | --- | --- |
| 1 | [F1 How the system works](F1-how-the-system-works/lesson.md) | architecture, test pyramid | all of `app/` |
| 2 | [F2 Python for testers](F2-python-for-testers/lesson.md) | reading and writing Python | `tests/api/test_auth.py` |
| 3 | [F3 HTTP and REST](F3-http-and-rest/lesson.md) | requests, status codes, tokens | `app/api/main.py` |
| 4 | [F4 SQL basics](F4-sql-basics/lesson.md) | queries, joins, grouping | `app/api/models.py` |
| 5 | [F5 pytest and fixtures](F5-pytest-and-fixtures/lesson.md) | tests, fixtures, scope | `tests/conftest.py` |
| 6 | [02 API testing and test design](02-api-testing/lesson.md) | choosing cases, permissions | `tests/api/test_claims.py` |
| 7 | [04 Database validation](04-database-validation/lesson.md) | stored data, constraints | `tests/db` |
| 8 | [03 Web automation](03-web-automation/lesson.md) | locators, waiting, page objects | `tests/web` |
| 9 | 01 Idempotency and concurrency | retries, race conditions | `tests/api/test_idempotency.py`, `test_concurrency.py` |
| 10 | [06 CI/CD and framework engineering](06-ci-cd-and-engineering/lesson.md) | pipeline, design decisions, git | `.github/workflows/ci.yml` |
| 11 | [05 Performance testing with JMeter](05-performance-testing/lesson.md) | load, stress, spike, soak, p95 | `tests/performance` |
| 12 | [11 Smoke, sanity and regression](11-test-tags/lesson.md) | which tests to run when | `pytest.ini` |
| 13 | [12 Checking with the browser](12-browser-devtools/lesson.md) | locators, requests and rows by hand | `app/web` |
| 14 | [13 Coverage by feature](13-coverage-by-feature/lesson.md) | finding what is missing | `docs/test-cases` |
| 15 | [10 Capstone](10-capstone/lesson.md) | build, test and teach a feature | everything |

You can take 12 right after F3, and 11 right after F5.

Lesson 01 text, practice, answers and Q&A are in the study plan document; copy them into `lessons/01-idempotency-concurrency/`.

Later: 07 AI agents, orchestration and guardrails, 08 Claude architecture, 09 Mobile automation with Appium.

## Inside each lesson
- `lesson.md`: the ideas, with real code.
- `practice.md`: exercises. Write your code in `tests/practice/`.
- `answers.md`: open it only after you have tried.
- `qa.md`: interview questions, and how to explain the topic to a junior.

After each lesson, write a short `notes.md` in its folder in your own words. If you cannot write it, you are not finished yet.

## When is a lesson done?
You **built** it (your tests pass, and fail when the rule is broken), you **understood** it (three questions without looking), and you **explained** it (teach-back score of 3 out of 4). The record is in [progress.md](progress.md).
