# 03 practice

Work in `tests/practice/test_03_web.py`. If the browser is missing, run `.venv\Scripts\python -m playwright install chromium`.

## 1. Extend the page object (must do)
In your practice file, write `class AdjusterPage(PortalPage)`. The brackets mean that it **inherits** everything from `PortalPage`. Add the methods `approve(claim_id)` and `reject(claim_id)`.

## 2. Reject a claim (must do)
The main suite tests approving in the browser, but not rejecting. Write it. After rejecting, both buttons must be gone from that row.

## 3. A failed claim keeps the user's work (must do)
Submit an amount above the limit. The user should see the error, and the amount and reason should still be in the form. The assertion you need is `to_have_value`.

## 4. Change of user (must do)
Log in as a customer, log out, and log in as the adjuster. The claim form must be hidden.

## 5. Make it flaky, then fix it (must do)
In exercise 2, replace one `expect` with a plain `assert` on `text_content()`. Run it 10 times:
```powershell
1..10 | ForEach-Object { .venv\Scripts\python -m pytest tests/practice/test_03_web.py -q }
```
What happens? If it always passes, does that make it safe? Change it back.

## 6. Bug hunt
Two adjusters look at the same pending claim. The first approves it. The second still has the old page open and clicks **Reject**. What should the second adjuster see? What do they really see?

Write it as a test: the page is open in the browser, and the first adjuster acts through the API. Then find the cause in `app/web/index.html` and write a bug report.

## Teach-back
A junior fixed a flaky test with `time.sleep(3)`. Explain why this is a problem and show the better way.
