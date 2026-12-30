# 02: API testing and test design

**After this lesson you can** choose test cases on purpose instead of guessing, and prove that your tests catch bugs.

Needs F3 and F5.

## What can go wrong with one endpoint?
For `POST /claims`, ask five questions:

| Question | Example here |
| --- | --- |
| Does the normal case work? | valid claim: 201 and `PENDING` |
| Is bad input refused? | amount 0, blank reason, missing policy |
| Are the business rules kept? | coverage limit, expired policy |
| Is access controlled? | no token, wrong role, someone else's policy |
| Is the effect right? | one row saved; none after a refusal |

## Choosing values
You cannot test every amount. Two techniques choose for you.

**Equivalence classes:** divide the input into groups that should behave the same, and test one from each. For the amount: too low, acceptable, too high, not a number.

**Boundary values:** mistakes cluster at the edges, because people write `>` where they meant `>=`. For a limit of 5000:

| Amount | Expected |
| --- | --- |
| 0 | refused |
| 1 | accepted |
| 5000 | accepted |
| 5001 | refused |

An amount of 9999 would also be refused, but it cannot tell a limit of 5000 from a limit of 6000. **5001 can.** That is exactly the first planted bug.

## Moving between states
```
            approve
PENDING ------------> APPROVED
   |
   +----------------> REJECTED
            reject
```
Test each allowed arrow, and also the arrows that must **not** exist: approved to rejected, rejected to approved, approved again.

## Permissions
Make a table of roles against actions. Every "no" cell is a test, and those are the ones people forget.

| | submit | approve | read own claim | read another's claim |
| --- | --- | --- | --- | --- |
| no token | 401 | 401 | 401 | 401 |
| customer | yes | 403 | yes | 404 |
| adjuster | 403 | yes | (has none) | yes |

## Good assertions
```python
assert response.status_code == 422                          # refused...
assert "coverage limit" in response.json()["detail"]        # ...for the right reason
```
Without the second line, the test would also pass if the claim were refused for a different reason, such as an expired policy.

Avoid `assert response.ok` when you know the exact code. `ok` is true for anything below 400.

## Can your test fail?
A test that always passes is worse than no test, because people trust it. This project has a **planted bugs** switch:
```powershell
$env:PLANTED_BUGS = "1"
.venv\Scripts\python -m pytest tests/api
Remove-Item Env:PLANTED_BUGS
```
With the switch on, the API accepts up to 1000 above the limit, and the boundary test must fail. Always remove the variable afterwards, or later runs will confuse you.

For rules with no planted bug, break the rule in `app/api/main.py` yourself, watch the test fail, and undo the change.

Next: `practice.md`.
