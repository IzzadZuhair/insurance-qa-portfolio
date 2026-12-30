# 02 questions

**How do you decide what to test on a new endpoint?**
Start from risk. Cover the normal case, bad input, business rules, permissions and the effect on data. Choose values with equivalence classes and boundaries.

**What is boundary value analysis?**
Testing at the edges of a valid range and just outside it, because off-by-one mistakes happen there. For a limit of 5000: 5000 and 5001.

**How do you know that your tests are any good?**
Check that they fail when the rule is broken. Here, `PLANTED_BUGS=1` adds known defects, and CI checks that exactly the expected tests fail. The general idea is called mutation testing.

**A test expects 422 and gets 422. Can it still be wrong?**
Yes. The request may have been refused for another reason. Check the error message too.

**Why use `requests` and pytest rather than Postman?**
Postman is good for exploring. Code is easier to review, reuse, combine with database checks and run in CI. Many teams use both.

**What do you do with a known bug that is not fixed yet?**
Report it, keep the test, and mark it `xfail` with a reason. Do not change the assertion to match the wrong behaviour.

## Explain it to a junior
Use a height limit for a ride: "at least 120 cm". Checking a 190 cm adult proves almost nothing. You check 119 and 120, because that is where a wrong sign would show.
