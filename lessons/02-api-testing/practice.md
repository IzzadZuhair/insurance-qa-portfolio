# 02 practice

Work in `tests/practice/test_02_api.py`. The main suite already covers policy 1, so these exercises test new ground.

## 1. Boundaries on another policy (must do)
Policy 3 belongs to `customer2` and has a limit of 10000. Choose the values around the limit, and test them with one parametrized test. When a claim is refused, check the reason as well.

Then run it with `PLANTED_BUGS=1`. Which value catches the bug?

## 2. A missing arrow (must do)
The main suite checks that an approved claim cannot be rejected. Write the opposite: a **rejected** claim cannot be approved. Check the final status too.

## 3. The client must not decide the status (must do)
A dishonest customer adds `"status": "APPROVED"` to the claim body. What should happen? Write the test.

## 4. Permission table (must do)
Write one parametrized test for a customer and an adjuster trying things they must not do. Aim for three or more cases.

## 5. Explore
Automated tests check what you already thought of. **Exploratory testing** looks for what nobody thought of. Spend 20 minutes on `POST /claims`:
- What does it do with amounts of different JSON types: `"100"`, `10.5`, `10.0`, `true`, `null`?
- Can the claims on one policy add up to more than its limit?

For each surprise, decide: is it a defect, a missing requirement, or fine? Write a bug report for one, using the template in `docs/bugs/README.md`.

## Teach-back
Explain boundary values using 5000, 5001 and 9999, and why the last is a weak choice.
