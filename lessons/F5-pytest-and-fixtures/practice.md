# F5 practice

Work in `tests/practice/test_f5.py`. You do not need to start the app: the `server` fixture does it.

## 1. First test (must do)
Write a test that calls `GET /health` and checks for status 200 and `"status": "ok"`.

## 2. Use fixtures (must do)
Write a test that gets the claim made by `new_claim_id` and checks that it is `PENDING` with an amount of 100. Which fixtures do you need? Which other fixtures do they bring in?

## 3. Write a fixture (must do)
Write a fixture `approved_claim_id` that takes a new claim and approves it. Use it in two tests:
- approving it again gives 409
- the customer who owns it can see the status `APPROVED`

## 4. Parametrize (must do)
Write one test that checks that **both** `customer1` and `customer2` can log in and have the role `customer`.

## 5. Break it (must do)
1. Run one of your tests with `--setup-show`. Which fixtures are marked `S` (session) and which `F` (function, meaning per test)?
2. Change your fixture to `@pytest.fixture(scope="session")` and run. Read the error. Why does pytest refuse?
3. Change an expected value so that a test fails. What does pytest show you?

## 6. Think
Suppose `new_claim_id` had session scope. Write down two tests that would each pass alone but fail together.

## Teach-back
Explain what a fixture is, and why `server` runs once while `new_claim_id` runs for every test.
