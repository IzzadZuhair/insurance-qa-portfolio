# 06: CI/CD and framework engineering

**After this lesson you can** explain the pipeline line by line, defend the framework's design, and work through a branch and pull request.

Needs lessons 02, 03 and 04.

## Git in five ideas
- A **commit** is a saved step with a message.
- A **branch** is a separate line of work. `main` should always work.
- **Push** sends your commits to GitHub.
- A **pull request** (PR) asks to bring a branch into `main`, and is where review happens.
- A **merge** brings it in.

## What CI does
**Continuous integration** runs the tests automatically on a clean machine for every change. "It works on my laptop" stops being an argument. **Continuous delivery** goes further and keeps the software ready to release; this project has CI only.

## Reading `.github/workflows/ci.yml`
| Part | Meaning |
| --- | --- |
| `on:` | when to run: a push to `main`, any pull request, or by hand |
| `jobs:` | independent pieces of work; they run at the same time |
| `runs-on: ubuntu-latest` | a new Linux machine for each job |
| `steps:` | commands, in order; a failing step stops the job |
| `services: postgres` | a real database started next to the tests |
| `env: TEST_DATABASE_URL` | the setting that points the tests at it |
| `if: always()` | upload the report even when the tests failed, which is when you need it |

The three jobs answer three questions:
1. `tests-sqlite`: does everything work? It runs the smoke tests first, and stops there if the build is dead.
2. `tests-postgres`: does it also work on a production-like database?
3. `planted-bugs-are-caught`: **would the tests notice if it did not?**

The third is unusual and worth showing in an interview. `tools/check_planted_bugs.py` passes only if exactly the expected tests fail, and each because of an assertion rather than a crash.

## Why the framework is built like this
| Decision | Reason | Cost |
| --- | --- | --- |
| The tests start the API themselves | one command, same on every machine | a few seconds at the start |
| Temporary database for each run | no leftovers from earlier runs | no test on old, messy data |
| Settings through environment variables | same tests for SQLite, PostgreSQL or a running server | you must know they exist |
| Each test creates its own data | any order, no hidden links | more requests |
| Page objects | one place to repair locators | one more file to learn |
| Test case IDs (`tc`) | link tests to risks and the plan | must be kept unique |

Being able to name the **cost** is what separates understanding a design from repeating it.

## Handling a red pipeline
1. Read the first failure, not the last.
2. Decide which kind it is: product bug, test bug, or environment.
3. Reproduce it locally with the same settings.
4. Fix the cause. Do not weaken the assertion, and do not just press "re-run" until it is green.

Next: `practice.md`.
