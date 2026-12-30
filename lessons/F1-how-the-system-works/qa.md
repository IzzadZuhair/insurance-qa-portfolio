# F1 questions

Cover the answers and say yours aloud first.

**What happens when a user submits a claim?**
The browser sends a POST request with a token and JSON to the API. The API checks the identity, role and business rules, saves a row in the database, and returns 201 with the new claim. The page then shows it.

**What is the test pyramid, and why does it have that shape?**
Many fast, focused tests at the bottom and few end-to-end UI tests at the top. Low tests run quickly and point to the cause. UI tests cover more at once, but are slower and can fail for reasons unrelated to the rule.

**Why not test everything through the UI?**
It is slow, a failure could come from any layer, and the UI can hide API problems because it blocks bad input first.

**Then why have UI tests at all?**
Only they prove that the parts work together for a real user: the button is there, it sends the right data and the result is shown.

## Explain it to a junior
Try a restaurant. The page is the waiter, the API is the kitchen that decides what can be cooked, and the database is the storeroom.

Then say where the comparison stops: a waiter is not needed here, because a customer can walk straight into this kitchen. That is why the kitchen must check every order itself.
