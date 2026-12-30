# 10 questions

**Tell me about a feature you tested from start to finish.**
Use this one. Situation: customers needed to withdraw claims. Task: make sure that a claim can never be both withdrawn and paid. Action: clarified the rules, wrote a state diagram and tests first, and tested at the API, database and UI. Result: use your real numbers and say what the race test showed on the buggy build.

**How do you test a race condition?**
Fire both requests at the same moment with a barrier, repeat many times with new data, and assert the rule: exactly one wins, and the stored row matches the winner. Then prove that the test fails on a build with the race.

**Why check at three layers? Is that not duplication?**
Each layer answers a different question. API: is the rule kept? Database: was the right thing stored? UI: can the user do it and see the result? The detailed cases stay in the API tests; the UI has only one.

**What did you decide not to test?**
Have a real answer. For example: other browsers, very large tables, and the migration of existing data, with the risk of each.

**What is a migration?**
A versioned script that changes the structure of a database while keeping its data.

## Explain it to a junior: the race
Two people reach for the last concert ticket. The buggy way: both look, both see one ticket, both take it. The safe way is one movement: "give me the ticket **if it is still there**". The database does that with `UPDATE ... WHERE status = 'PENDING'`.
