# 11: Smoke, sanity and regression

**After this lesson you can** tag a test, run the right set at the right moment, and explain the difference.

Needs F5.

## The idea
You do not always have time to run everything. Tags divide the tests by the **question** they answer.

| Tag | Question | When | Here |
| --- | --- | --- | --- |
| `smoke` | Is the build alive? | on every new build, first | 8 test cases, a few seconds |
| `sanity` | Does this feature still make sense? | after a change to that feature | the main rules of each feature |
| `regression` | Did we break anything? | before a merge or a release | every numbered test |

Think of a car. **Smoke:** does the engine start? **Sanity:** the brakes were repaired, so do the brakes work? **Regression:** the full yearly inspection.

If smoke fails, stop. There is no point in inspecting a car that does not start.

## In the code
At the top of each file, one line tags every test in it:
```python
pytestmark = pytest.mark.regression
```
Some tests get one more tag:
```python
@pytest.mark.sanity
@pytest.mark.tc("TC-PAY-002")
def test_pending_claim_cannot_be_paid(...):
```
So a sanity test is also a regression test. The tags are listed in `pytest.ini`. Because of `--strict-markers`, a spelling mistake such as `@pytest.mark.somke` is an error. Without that setting, the test would silently disappear from the smoke run.

## Running them
```powershell
.venv\Scripts\python -m pytest -m smoke
.venv\Scripts\python -m pytest -m sanity
.venv\Scripts\python -m pytest -m sanity -k payment         # sanity tests of one feature
.venv\Scripts\python -m pytest -m "smoke or sanity"
.venv\Scripts\python -m pytest -m regression
.venv\Scripts\python -m pytest -m smoke --collect-only -q   # list them, run nothing
```

## How to choose
Ask in this order:
1. If this fails, is the whole build useless? Then **smoke**.
2. Is it one of the few rules this feature exists for? Then **sanity**.
3. Otherwise it stays **regression** only.

Most tests stop at step 3, and that is right. **If everything is smoke, nothing is smoke.** A smoke run of 20 minutes is one that people skip.

## Words differ between teams
Some teams call smoke tests "build verification tests". Some use "sanity" and "smoke" for the same thing. On a new team, ask: "What do you mean by sanity, and when do you run it?"

Next: `practice.md`.
