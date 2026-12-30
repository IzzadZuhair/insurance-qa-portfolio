# 12 practice

Start the app with `.venv\Scripts\python tools/run_app.py`.

## 1. Follow one claim (must do)
Submit a claim for 250. Fill in the table:

| Where | What I see |
| --- | --- |
| Page: message and status | |
| Network: method, status code, payload | |
| Database: the row in `claims` | |
| Database: the row in `claim_events` | |

## 2. Five locators (must do)
Without the tester tools, use Elements to write the Playwright locator for: the username box, the status filter, the "Next" button, the status of your claim, and the total of paid claims. Check each one in the Console. Then compare with the Locators tab.

## 3. Refused before or after? (must do)
Submit a claim for `0`, and then one for `5001`, both on policy 1. Watch Network. Which one sends a POST request? Why does it matter for your test cases?

## 4. Skip the page (must do)
Right-click a POST `claims` request, choose **Copy**, then **Copy as fetch**. Paste it into the Console, change the amount to `-5` and remove the `Idempotency-Key` line. Run it. What answers now: the page, the API or the database?

## 5. Offline
Set Network to **Offline** and submit a claim. What does the user see? Go back online and submit again without changing anything. How many claims are there?

## 6. Find the planted bug
Stop the app and start it with `tools/run_app.py --bugs`. Get a quote for Motor, age 60, coverage 10000. Is the price right? Use the Network tab to decide whether the page or the server is wrong.

## Teach-back
A junior says: "The page shows the wrong amount, so it is a front-end bug." Show them how to find out.
