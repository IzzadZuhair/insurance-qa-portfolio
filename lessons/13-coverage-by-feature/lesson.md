# 13: Test coverage, feature by feature

**After this lesson you can** find the test cases for any feature, see what is missing, and defend what you leave out.

Needs 02, 04 and 11.

## What coverage means
**Coverage** answers "how much did we test?", and there is more than one way to count:

| Kind | Counts | Can hide |
| --- | --- | --- |
| Requirement coverage | rules that have a test | rules that nobody wrote down |
| Risk coverage | dangers that have a test | dangers nobody thought of |
| Code coverage | lines that ran | a line can run without its result being checked |

This project works with the first two. It does not measure code coverage. **100% of anything is not the goal; no unpleasant surprise is.**

## Eight questions for every feature
Example: paying a claim.

| Question | Test |
| --- | --- |
| **Normal:** does it work? | an approved claim is paid |
| **Edges:** last allowed, first refused? | none here: there is no amount to type |
| **Wrong input:** empty, wrong type, too long? | a claim that does not exist |
| **Permission:** no login, wrong role, someone else's? | a customer pays their own claim |
| **State:** refused when it should be? | pending, rejected, already paid |
| **Repeat:** twice, or at the same moment? | five payments together |
| **Side effects:** what was stored, and not stored? | one row in `payments`; none after a refusal |
| **Next feature:** does the result work there? | history and dashboard change |

An empty row is fine **if you can say why**.

## What beginners cover, and what seniors add
Beginners usually test the first question and part of the third. Seniors spend most of their time on the last five, because those bugs cost money and are hard to see.

The five that are missed most often:
1. **Someone else's data** with a valid login. Every new address needs this test, also search and notes.
2. **Nothing happened** after a refusal: no row, no history line.
3. **An old page:** the screen shows a button, but the data has changed since.
4. **The same thing twice:** a double click, a retry, two people.
5. **Between two features:** each works alone, but not together.

## Which layer?
Choose the lowest layer that can prove it. The nine prices are tested through the API in well under a second. In the browser, one price is enough: it proves that the page sends and shows the values.

## Where to look
- `docs/test-cases/coverage-matrix.md`: how many tests, per feature, layer and tag
- `docs/test-cases/feature-guide.md`: rules, commonly missed cases and known gaps
- `/senior-tester payments`: a walk through one feature with a senior tester

Next: `practice.md`.
