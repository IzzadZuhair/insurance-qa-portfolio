# 06 practice

## 1. Read the pipeline (must do)
Answer from `ci.yml` and `tests/conftest.py`:
1. Which tests do not run on PostgreSQL? What could be the reason?
2. The app never receives `TEST_DATABASE_URL`. How does it end up using that database?
3. The API in the CI job is not started by any step. Who starts it?
4. The tests failed. Where do you find the HTML report?

## 2. Run the third job on your machine (must do)
```powershell
.venv\Scripts\python tools/check_planted_bugs.py
```
Then read `find_problems`. Why is it not enough to check that "some tests failed"?

## 3. Your first pull request (must do)
Put your practice work on a branch:
```powershell
git switch -c practice-lessons
git status
git add tests/practice lessons/progress.md
git commit -m "Add practice tests for lessons F2 to 04"
git push -u origin practice-lessons
```
Open the pull request on GitHub and watch the jobs. Read `git status` before every `git add`: know what you are adding.

## 4. Add your tests to the pipeline (must do)
CI does not run `tests/practice` yet. On your branch, change the `tests-sqlite` job so that it does. Push, and check in the log that your tests ran.

## 5. Make it red on purpose (must do)
On the branch, change one expected value in a practice test and push. Find the failure in the log, download the report, then fix it and push again.

## 6. Think
1. Your team wants to skip the UI tests on pull requests because they are slow. What do you suggest?
2. A colleague adds automatic retries, so that a failing test runs up to three times. What is good and bad about it?

## Teach-back
Explain the `planted-bugs-are-caught` job to a manager who does not code. Say what risk it reduces.
