# F2 questions

**What is the difference between a list and a dictionary?**
A list is ordered and you use a position: `claims[0]`. A dictionary uses names: `claim["amount"]`. A JSON response is often a list of dictionaries.

**When would you use `claim.get("x")` instead of `claim["x"]`?**
When the key may be missing and that is acceptable. In a test, `claim["x"]` is often better, because a missing field should fail loudly.

**What is `self`?**
The particular object the method was called on. `page.login()` runs `login` with `self` set to `page`.

**What is a decorator?**
Something written with `@` above a function that registers it or adds behaviour. pytest uses decorators for fixtures and markers.

**How do you read a traceback?**
From the bottom: the error type and message, then the nearest line in your own code, then the callers above it.

## Explain it to a junior
Dictionary: "It is a form with labelled boxes. You ask for the box called *amount*, not for box number 2."

Class: "`ClaimBook` is the design of a notebook. `ClaimBook()` gives you one real notebook. Two notebooks have the same design and different contents."
