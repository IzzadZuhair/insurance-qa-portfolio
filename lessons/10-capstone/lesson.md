# 10: Capstone. Withdraw a claim

You have read and tested other people's code. Now you build a feature through every layer, test it, and teach it.

**The request from the product owner:** "Customers sometimes submit a claim by mistake. Let them withdraw it."

## Before any code: ask questions
A request like this is never complete. Write down your questions first. These are the answers for this exercise:

| Question | Answer |
| --- | --- |
| Who can withdraw? | Only the customer who owns the claim |
| When? | Only while it is `PENDING` |
| What happens to the claim? | It stays, with the status `WITHDRAWN` |
| Can it be undone? | No; submit a new claim |
| What if an adjuster decides at the same moment? | Exactly one of the two succeeds |

## The design
```
              approve
PENDING -------------------> APPROVED
   |  \       reject
   |   `-------------------> REJECTED
   |          withdraw (owner)
   `-----------------------> WITHDRAWN
```
**Endpoint:** `POST /claims/{id}/withdraw`

| Situation | Answer |
| --- | --- |
| owner, pending | 200, status `WITHDRAWN` |
| no token | 401 |
| adjuster | 403 |
| another customer, or unknown claim | 404 |
| already decided or withdrawn | 409 |

## Where the code changes
1. `app/api/models.py`: the database must allow the new status.
2. `app/api/main.py`: the endpoint. Read `decide` first; the same atomic idea applies.
3. `app/web/app.js`: a button for the customer.
4. The new status also touches other features: the status filter (`list_claims` and `index.html`) and the history. A change that reaches further than you expected is normal; looking for it is part of the job.

## Two traps
**An existing database keeps its old rules.** `create_all` creates missing tables, but does not change existing ones. Your `insurance.db` will still refuse `WITHDRAWN`. For practice data, stop the app and delete `insurance.db`. In a real system you would write a **migration**: a script that changes the tables and keeps the data.

**A new test can break the planted-bugs check.** `tools/check_planted_bugs.py` demands that exactly the expected tests fail. A good race test for withdrawing will also catch planted bug 2, so the list must be updated.

Next: `practice.md`.
