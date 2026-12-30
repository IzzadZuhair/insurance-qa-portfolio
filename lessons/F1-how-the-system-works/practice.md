# F1 practice

Run every command in PowerShell from the repo root (`insurance-qa-portfolio`).

These lessons call `.venv\Scripts\python` directly, so you do not need to activate the virtual environment.

## 1. Run the app (must do)
```powershell
.venv\Scripts\python -m uvicorn app.api.main:app --reload
```
Open http://127.0.0.1:8000. Log in as `customer1` / `pass123` and submit a claim. Log out, log in as `adjuster1` / `pass123`, and approve it. Stop the server with Ctrl+C when you finish the lesson.

## 2. Watch the traffic (must do)
Press F12 in the browser and open the **Network** tab. Submit another claim and click the `claims` request that says POST. Write down:
- the method and the status code
- one request header that you recognise
- the request body (Payload)
- the response body

## 3. See it in the database (must do)
In a second PowerShell window:
```powershell
.venv\Scripts\python -m sqlite3 insurance.db "SELECT id, amount, reason, status FROM claims"
```
Find your claim. What changed between the browser, the API response and the row, and what stayed the same?

## 4. Find the code (must do)
Without looking at the lesson, find the line of code that:
1. shows "Amount must be a whole number greater than 0"
2. refuses an amount above the coverage limit
3. stops the database from storing an amount of 0

## 5. Run the tests (must do)
```powershell
.venv\Scripts\python -m pytest tests/api tests/db
.venv\Scripts\python -m pytest tests/web --headed
```
Which is slower per test? Why?

## 6. Think
The web page already refuses an amount of `0`. A teammate says the API test for `0` is a waste of time. What do you answer?

## Teach-back
Draw the three parts on paper without looking. Explain to the coach what happens between the click and the message "Claim submitted".
