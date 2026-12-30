# F3 practice

Start the app in one PowerShell window and leave it running:
```powershell
.venv\Scripts\python -m uvicorn app.api.main:app --reload
```

## 1. Use the built-in API page (must do)
Open http://127.0.0.1:8000/docs. This page is generated from the code. Try `POST /auth/login` with `customer1` / `pass123` and copy the token.

Now open `GET /claims`, type `Bearer <your token>` in the `authorization` box, and execute it. You get a 401, although your token is right. Look at the **Curl** box, which shows what was really sent. What is missing?

## 2. Predict, then check (must do)
Write your prediction **before** you run exercise 3.

| # | Who | Request | Your prediction | Real |
| --- | --- | --- | --- | --- |
| a | nobody | `GET /claims` | | |
| b | customer1 | `POST /claims`, amount 100, policy 1 | | |
| c | customer1 | `POST /claims`, amount 5001, policy 1 | | |
| d | customer1 | `POST /claims`, amount 100, policy 3 (not theirs) | | |
| e | customer1 | approve the claim from b | | |
| f | adjuster1 | approve the claim from b | | |
| g | adjuster1 | approve the claim from b again | | |
| h | adjuster1 | `GET /claims/abc` | | |
| i | customer1 | `DELETE /claims/1` | | |
| j | adjuster1 | `POST /claims` with an empty body `{}` | | |

## 3. Write the script (must do)
Create `tests/practice/f3_by_hand.py`. Write a `login(username)` function that returns headers. Then send requests a to j and print the letter and the status code for each. Run it:
```powershell
.venv\Scripts\python tests/practice/f3_by_hand.py
```
For every wrong prediction, find the line in `app/api/main.py` that explains the real answer.

## 4. Think
1. Request j breaks two rules at once: wrong role and an invalid body. Which one does the server report, and why is that order sensible?
2. Which of the requests above changed data?

## Teach-back
Explain 401, 403 and 404 to the coach with one example each from this insurance system.
