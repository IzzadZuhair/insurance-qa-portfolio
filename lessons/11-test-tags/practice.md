# 11 practice

## 1. Run each set (must do)
Run `smoke`, `sanity` and `regression`. Write down the number of tests and the time for each.

## 2. Guess the tag (must do)
Decide first, then look in the code:
1. A customer can log in.
2. A note of 501 characters is refused.
3. An approved claim cannot be paid twice.
4. Search ignores upper and lower case.
5. The database tables exist.

## 3. Which set catches it? (must do)
Make one change at a time in `app/api/policies.py`. Run all three sets, note which ones fail, and undo the change.

| Change | Smoke | Sanity | Regression |
| --- | --- | --- | --- |
| `"Motor": 3` becomes `"Motor": 4` | | | |
| `else 60` becomes `else 61` | | | |
| `multiple_of=1000` becomes `multiple_of=500` | | | |

What does the last row teach you about running only smoke before a release?

## 4. Make a spelling mistake (must do)
In `tests/practice/test_11_tags.py`, write a small test with `@pytest.mark.somke`. Run it and read the error. Correct it, and run it with `-m smoke`.

## 5. Think
Your manager says: "Smoke takes only 4 seconds. Put all the important tests in it." What do you answer?

## Teach-back
Explain the three tags without using the car. Choose your own example, such as a restaurant or a phone.
