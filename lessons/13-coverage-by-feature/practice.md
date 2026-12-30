# 13 practice

Work in `tests/practice/test_13_coverage.py`.

## 1. List before you look (must do)
Choose **notes**. Write your own test cases for the eight questions on paper. Only then open `tests/api/test_notes.py` and the feature guide. What did you miss? What did you find that they do not have?

## 2. Read the matrix (must do)
Open `docs/test-cases/coverage-matrix.md`. Payments has 14 test cases, and concurrency has 3. Does that mean payments is tested better? Which dash worries you most?

## 3. Fill a gap (must do)
Quotes refuse an age of 17. Nobody tests whether **buying** refuses it too. Write the test, and check that no policy was stored.

## 4. The same thing twice (must do)
Send the same request to `POST /policies` twice, as a phone does on a bad connection. How many policies are there? Is it a bug? What would you ask the product owner?

## 5. Next feature (must do)
Buy a policy with a coverage of 2000. Test that a claim of 2001 on it is refused, for the right reason.

## 6. A senior's review
Type `/senior-tester review` and let it look at your tests.

## Teach-back
Explain to a manager why "we have 126 test cases" does not answer the question "is it safe to release?".
