# F5: pytest and fixtures

**After this lesson you can** write a test, share setup with a fixture, and explain how this framework starts the API by itself.

## A test
pytest collects files named `test_*.py` and functions named `test_*`. A test passes if nothing raises an error. `assert` raises one when its condition is false.

```python
def test_adjuster_can_approve(base_url, adjuster_headers, new_claim_id):
    # arrange: the fixtures prepared a claim and a login
    # act
    response = requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    # assert
    assert response.status_code == 200
    assert response.json()["status"] == "APPROVED"
```
**Arrange, act, assert** is the shape of almost every good test.

## Fixtures
Where do `base_url` and `new_claim_id` come from? They are **fixtures**: functions that prepare something. pytest sees the parameter name, finds the fixture with that name, runs it, and passes in the result.

```python
@pytest.fixture
def new_claim_id(base_url, auth_headers, policy_id):
    response = requests.post(...)
    return response.json()["id"]
```
Fixtures can use other fixtures. Fixtures in `conftest.py` are available to every test in that folder and below, with no import.

**Setup and cleanup** use `yield`. What comes after it runs when the fixture is finished, even if the test failed:
```python
@pytest.fixture
def something():
    thing = start()     # setup
    yield thing         # the test runs now
    thing.stop()        # cleanup
```

**Scope** says how often a fixture runs. The default is once per test. `scope="session"` means once per run.

| Fixture | Scope | Why |
| --- | --- | --- |
| `server` | session | starting the API is slow |
| `auth_headers` | session | a token is only read, never changed |
| `new_claim_id` | test | tests change the claim, so each needs its own |

The rule: share what is expensive and read-only; create fresh what a test changes.

## How the framework starts the API
Read the `server` fixture in `tests/conftest.py`:
1. It makes a path for a temporary database.
2. It asks Windows for a free port, so it cannot clash with your running app.
3. It starts the API as a separate process with those settings.
4. It calls `/health` until the API answers, for up to 30 seconds. This is **polling**. It is better than a fixed sleep: no longer than needed, and a clear error if it never works.
5. After `yield`, it stops the process.

So the tests never touch `insurance.db`.

## Same test, many values
```python
@pytest.mark.parametrize("amount", [0, -1, -500])
def test_amount_must_be_greater_than_zero(base_url, auth_headers, amount):
    ...
```
pytest runs and reports this as three tests.

## Expecting an error
```python
with pytest.raises(IntegrityError):
    insert_claim(db, amount=-5)
```
This passes only if that error is raised.

## Useful commands
```powershell
.venv\Scripts\python -m pytest tests/practice            # one folder
.venv\Scripts\python -m pytest tests/api -k expired      # names containing "expired"
.venv\Scripts\python -m pytest tests/api -x              # stop at the first failure
.venv\Scripts\python -m pytest tests/api -s              # show print output
.venv\Scripts\python -m pytest tests/api --setup-show    # show fixtures starting and stopping
```

Next: `practice.md`.
