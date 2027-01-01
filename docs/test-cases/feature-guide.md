# Feature guide: how a senior tests each feature

For each feature: the rules, what could go wrong, what is covered, what people commonly miss, and what this project does **not** test yet. For a guided tour type `/senior-tester payments` (or another feature) in Claude Code.

All test cases are in [test-cases.csv](test-cases.csv), and the counts are in [coverage-matrix.md](coverage-matrix.md).

**Reading an ID:** `TC-PAY-001` is an API test, `TC-PAY-101` a database test and `TC-PAY-201` a web test of the same feature. The older API, DB, WEB, IDEM and CON groups number their tests from 001.

## Login and logout
**Rules:** a correct username and password give a token. The token is needed for everything else. Logout ends it.
**Worst case:** someone acts as another person.

| Covered | Test cases |
| --- | --- |
| Right, wrong and missing password | TC-API-001 to 003, TC-WEB-001, 002 |
| No token and a false token | TC-API-004 |
| The token is dead after logout; other sessions live on | TC-SES-002, 003 |
| The next user does not see the last user's input | TC-SES-201 |

**Commonly missed:** testing that the logout *button* works, but not that the old token stops working.
**Not covered:** many wrong passwords in a row (the app has no lock), and tokens that expire (they never do). Both are missing requirements: ask the product owner.

## Claims
**Rules:** a customer claims on their own active policy, for 1 up to the coverage limit, with a reason of 1 to 200 characters.
**Worst case:** the company pays too much.

| Covered | Test cases |
| --- | --- |
| Amount 0, the limit and one above it | TC-API-011 to 013 |
| Reason blank, 200 and 201 characters | TC-API-014, 015 |
| Expired, foreign and unknown policy | TC-API-018 to 020 |
| Someone else's claim | TC-API-022, 023 |
| What was stored, and nothing after a refusal | TC-DB-006, 007 |

**Commonly missed:** testing 9999 instead of 5001; checking the status code but not the reason for the refusal; not checking that a refused claim left no row.
**Not covered:** lesson 02 asks you to explore this feature yourself, so its gaps are not listed here.

## Decisions (approve and reject)
**Rules:** an adjuster decides a pending claim, once.
**Worst case:** one claim is both approved and rejected.

| Covered | Test cases |
| --- | --- |
| Approve, reject, and who decided | TC-API-025, 026, TC-DB-008, TC-WEB-007 |
| Deciding again | TC-API-027, 028 |
| Two adjusters at the same moment | TC-CON-001, 002 |
| A customer tries it | TC-API-005, TC-WEB-008 |

**Commonly missed:** hiding the button from customers and never calling the API as a customer. A hidden button protects nothing.
**Not covered:** rejecting in the browser. It is an exercise in lesson 03.

## Retries (idempotency)
**Rules:** the same request with the same key creates one claim.
**Worst case:** a bad connection leads to two payouts.
**Covered:** TC-IDEM-001 to 008, a double click in TC-WEB-006, and the history of a retry in TC-HIST-101.
**Commonly missed:** the same key with *different* content (TC-IDEM-003), and another user with the same key (TC-IDEM-007).
**Not covered:** keys are kept for ever. When may an old key be used again?

## Quotes and policies
**Rules:** the price depends on product and age; see the table in `app/api/policies.py`. A quote saves nothing.
**Worst case:** every policy is sold at the wrong price, and nobody notices for months.

| Covered | Test cases |
| --- | --- |
| Every product with every age group | TC-POL-002 |
| Ages 18, 25, 26, 59, 60 and 75 | TC-POL-003 |
| Invalid age, coverage and product | TC-POL-004 to 006 |
| The customer sends their own price | TC-POL-009 |
| A bought policy can be claimed | TC-POL-008 |
| An old price disappears when the form changes | TC-POL-202 |

**Commonly missed:** copying the app's formula into the test, which repeats its mistakes; testing ages 20, 40 and 70 but not 25, 26, 59 and 60.
**Not covered:** *buying* with an invalid age, and a retry of a purchase. Both are exercises in lesson 13.

## Search, sort and pages
**Rules:** all filters work together; a customer finds only their own claims; the total counts every match.
**Worst case:** a claim is hidden and nobody knows.

| Covered | Test cases |
| --- | --- |
| Finds what matches, and only that | TC-SRCH-001, 201 |
| Upper and lower case, and the `%` sign | TC-SRCH-002, 003 |
| Nothing found | TC-SRCH-004, 202 |
| All pages together show every claim once | TC-SRCH-007 |
| Someone else's claims | TC-SRCH-009 |

**Commonly missed:** the permission test on search; page 0 and the page after the last one; checking that one result is right without checking that no result is missing.
**Not covered:** a claim that is added while someone is between page 1 and page 2, and speed with 100,000 claims.

## Notes
**Rules:** the owner and any adjuster read and write; 1 to 500 characters.
**Worst case:** private details leak.

| Covered | Test cases |
| --- | --- |
| Both sides can talk | TC-NOTE-001, 201 |
| Another customer reads or writes | TC-NOTE-002, 003 |
| Length and blank text | TC-NOTE-005 |
| Quotes, other alphabets and HTML | TC-NOTE-006, 202 |

**Commonly missed:** protecting the claim but not its notes; checking that text is *stored* safely but not that it is *shown* safely.
**Not covered:** the same note sent twice by a retry.

## History
**Rules:** every successful action adds one line. Lines are never changed.
**Worst case:** nobody can prove who approved a payment.
**Covered:** the full story in order (TC-HIST-001), no line after a refusal (002), access (003), no way to change it (004), and one line for a retry (101).
**Commonly missed:** the refused actions. Everybody tests that a line appears; few test that it does not.
**Not covered:** the times. Are they in UTC, and are they correct?

## Payments
**Rules:** an adjuster pays an approved claim, once, for the claim amount.
**Worst case:** paying twice. The money is gone.

| Covered | Test cases |
| --- | --- |
| Pay the right amount | TC-PAY-001, 101, 201 |
| Pay a pending or rejected claim | TC-PAY-002, 003, 102, 202 |
| Pay twice: in a row, at the same moment, from an old page | TC-PAY-004, 005, 203 |
| The database refuses a second payment by itself | TC-PAY-103 |
| A customer pays their own claim | TC-PAY-006 |

**Commonly missed:** the old page that is still open on another screen; looking only at the answer and not in the `payments` table.
**Not covered:** the same adjuster may approve **and** pay. Many companies require two people. Ask the product owner.

## Dashboard totals
**Rules:** customers see their own totals, adjusters see all.
**Worst case:** a manager decides with a wrong number.
**Covered:** each step of a claim (TC-DASH-001), rejected claims (002), own claims only (003), a comparison with SQL (101), and the page itself (201).
**Commonly missed:** testing on an empty database, where 0 equals 0 and everything passes.
**Not covered:** whether the totals are right for a very large number of claims. Speed is covered by the performance tests, which found PERF-1 here (see `docs/bugs`).

## Whole journeys (end to end)
**Purpose:** prove that the page, the server and the database agree when several features are used together.
**Covered:** submit, approve and pay (TC-E2E-001); buy a policy and claim on it (TC-E2E-002); a rejected claim is never paid (TC-E2E-003).
**Commonly missed:** the journey that ends badly; using anything except the default choice in a list.
**Commonly overdone:** testing every rule this way. The suite becomes slow, and a failure is hard to explain.

## Not covered anywhere
Speed and load, browsers other than Chromium, screen readers, and upgrading a database that already holds data. These are decisions, not accidents. Being able to say what you did **not** test is part of the job.
