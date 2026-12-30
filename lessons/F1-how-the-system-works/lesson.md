# F1: How the system works

**After this lesson you can** draw the system, follow one claim through every layer, and say which kind of test checks which part.

## The story
A customer has an insurance policy. Something breaks, so they submit a **claim** for money. An **adjuster** at the insurance company approves or rejects it. Everything in this repo serves that story.

## The parts
```
 Browser                 API (server)              Database
 app/web/index.html      app/api/main.py           insurance.db
 app/web/app.js          app/api/models.py         tables: users, policies,
                                                   claims, payments and more
     |   HTTP request         |        SQL             |
     | ---------------------> | ---------------------> |
     | <--------------------- | <--------------------- |
         HTTP response (JSON)          rows
```

- **Web page (front end):** what the user sees. It checks simple things, such as "amount is a whole number", and sends requests to the API.
- **API (back end):** where the business rules live. `main.py` holds login and claims; the other features have their own small files next to it. "The amount must not be above the coverage limit" is decided here.
- **Database:** where data stays after the server stops. It has its own last-line rules, such as "amount must be above 0".

Each part runs separately and talks to the next through an agreed format. That is why each can be tested separately.

## Follow one claim
1. You click **Submit claim**. The `submit` handler in `app/web/app.js` checks the amount and calls `api("/claims", ...)`.
2. The browser sends `POST /claims` with a **token** (who you are) and **JSON** (the claim).
3. In `app/api/main.py`, `create_claim` runs. `require_role("customer")` from `security.py` has already checked who you are. The function then checks the reason, the policy and the limit.
4. `Claim(...)` from `app/api/models.py` describes one row. `db.commit()` saves it.
5. The API answers `201` and the new claim as JSON.
6. The page shows "Claim #7 submitted" and reloads the table.

## Why the same rule appears more than once
A negative amount is refused by the web page, by the API and by the database. This is **defence in depth**. The page gives a fast, friendly message, but anyone can skip the page and call the API directly. The database protects the data even if the API has a bug.

For a tester this means: **a rule that works in the UI is not proven to work in the API.** Test it where it is enforced.

## Where the tests connect
| Tests | Talk to | Speed | Good at |
| --- | --- | --- | --- |
| `tests/api` | the API over HTTP | fast | business rules, permissions |
| `tests/db` | the database with SQL | fast | what was really stored |
| `tests/web` | a real browser | slowest | what the user sees and can do |

Many fast tests low down and a few slow ones at the top is called the **test pyramid**. UI tests are valuable, but they are slower and break for more reasons, so check each rule at the lowest layer that can prove it.

## Words to know
**Client:** the side that asks. **Server:** the side that answers. **Endpoint:** one address and method the API offers, such as `POST /claims`. **System under test (SUT):** the thing being tested; here, everything in `app/`.

Next: `practice.md`.
