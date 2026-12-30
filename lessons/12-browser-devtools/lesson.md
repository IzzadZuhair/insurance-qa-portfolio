# 12: Checking with the browser

**After this lesson you can** follow one click through the page, the request and the database, and check your own locators.

Needs F1 and F3.

## Start
```powershell
.venv\Scripts\python tools/run_app.py
```
Open http://127.0.0.1:8000 and log in as `customer1` / `pass123`. This command also switches on the database view.

## Two tools, one purpose
**DevTools** (press F12) is in every browser and works on every website. This is what you will use at work.
**Tester tools** (the button in the top bar) is a panel made for this app, to help you learn.

| I want to see | DevTools | Tester tools |
| --- | --- | --- |
| the locator | Elements | Locators |
| the request and response | Network, then Fetch/XHR | API requests |
| the stored rows | not possible | Database |

**A browser cannot see a database.** It sees HTML and HTTP, nothing else. The Database tab works only because this app has a special address, `/dev/tables`, that sends the rows. It needs no login, so it is off by default. In a real system it would be a serious security hole, and at work you would use a SQL tool instead.

## Elements: check a locator
1. Click the arrow in the corner of DevTools, then click **Submit claim**.
2. You see its HTML: `<button type="submit" id="submit-claim" data-testid="submit-claim">`.
3. Open **Console** and check that your locator finds exactly one element:
```js
document.querySelectorAll('[data-testid="submit-claim"]').length
```
`1` is good. `0` means a mistake, or the element is not there yet. More than `1` makes Playwright stop with a "strict mode" error when it has to click.

In Playwright, the same locator is `page.get_by_test_id("submit-claim")`.

## Network: check a request
Choose **Fetch/XHR** to hide images and styles. Submit a claim, and click the `claims` line that says POST. Read it in this order:
1. **Status:** 201?
2. **Payload:** did the page send what the user typed?
3. **Response:** is the answer right?
4. **Headers:** is `Authorization` there?

This order also tells you **whose bug it is**:

| Request | Response | Page | Look in |
| --- | --- | --- | --- |
| wrong | | | the page (`app/web`) |
| right | wrong | | the server (`app/api`) |
| right | right | wrong | the page again |

## Database: check the row
Open **Database** in the tester tools and choose `claims`. The newest row is on top. Compare the amount, reason and status with what you typed. Then look in `claim_events`: there is one new line with `SUBMITTED`.

You can also use SQL, as in F4:
```powershell
.venv\Scripts\python -m sqlite3 insurance.db "SELECT * FROM claim_events"
```

## Bad connections
In **Network**, change "No throttling" to a slow profile, or to **Offline**. Testers on fast laptops forget this. It shows double clicks, missing messages and pages that never finish loading.

Next: `practice.md`.
