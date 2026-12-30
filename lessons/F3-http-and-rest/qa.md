# F3 questions

**What is the difference between 401 and 403?**
401: the server does not know who you are. 403: it knows, but you do not have permission.

**When is 409 better than 422?**
409 when the request is fine by itself but clashes with the current state, such as approving a decided claim. 422 when the content is unacceptable, such as a negative amount.

**Why return 404 for another customer's claim?**
So that an attacker cannot learn which claim IDs exist. The test should check for 404, and that no claim data is in the body.

**What do you check in an API response besides the status code?**
The important body fields, the error message, headers where they matter, and the effect: was the data really saved, or really not saved?

**Is POST safe to retry?**
Not by default: a retry may create a second claim. The `Idempotency-Key` header solves this (lesson 01).

## Explain it to a junior
Use an office building. 401: the guard asks for your badge and you have none. 403: your badge works, but not for this floor. 404: "there is no such room", which the guard may also say about a secret room.
