# 10 practice

Work on a branch: `git switch -c withdraw-claim`. This time the tests go in the main suites, with test case IDs from `TC-WD-001` and `pytestmark = pytest.mark.regression` under the imports.

## 1. Plan (must do)
Before coding, write a short test plan: the risks, the cases, and which layer checks each one. Show it to the coach.

## 2. Tests first (must do)
Create `tests/api/test_withdraw.py`. Write a test for each row of the design table, run them and watch them fail. This is **test-driven development**: the failing test shows what is missing.

## 3. Build the API (must do)
Change `models.py` and `main.py` until the tests pass. Then run all of `tests/api` and `tests/db`, to check that nothing else broke. That is a **regression test**.

## 4. Check the data (must do)
- The row says `WITHDRAWN`, and `decided_by` is still NULL.
- A refused withdrawal changes nothing.

## 5. The race (must do)
Write a test in which a withdrawal and an approval arrive together. Use the ideas in `tests/api/test_concurrency.py`. Assert the rule, not the winner.

## 6. The page (must do)
Add a **Withdraw** button for the customer on pending claims, and a web test. Is a second click a problem?

## 7. Finish the job (must do)
```powershell
.venv\Scripts\python -m pytest tests/api tests/db tests/web
.venv\Scripts\python tools/check_planted_bugs.py
.venv\Scripts\python tools/export_test_cases.py
```
Update `docs/test-plan.md`, and open a pull request that explains what changed, how you tested it and what you did not test.

## 8. Prove that your tests work (must do)
Break your own feature in three ways, one at a time, and note which test catches each:
1. Remove the `status == "PENDING"` condition.
2. Remove the check that the customer owns the claim.
3. Remove the button from the page.

If nothing fails, a test is missing.

## Final teach-back
Give a 10-minute talk to the coach, who plays a junior joining your team:
1. The system in one drawing.
2. The withdraw feature from the click to the row.
3. How it is tested at each layer, and why there.
4. The race, and how one SQL statement prevents it.
5. One thing you would do differently.

You need a score of 3 or more. Then give the same talk to a real person.
