# 03: Web automation with Playwright

**After this lesson you can** write a stable browser test, use a page object, and find out why a UI test failed.

Needs F5, and lesson 02 is useful.

## The page behind the page
A web page is a tree of **elements**. Playwright finds an element, then acts on it.
```html
<input id="amount" data-testid="amount">
<button data-testid="submit-claim">Submit claim</button>
```

## Locators
A **locator** describes how to find an element. Choose one that survives a redesign:

| Locator | Good because / weak because |
| --- | --- |
| `page.get_by_test_id("submit-claim")` | made for tests; used first in this project |
| `page.get_by_role("button", name="Submit claim")` | how users and screen readers see it; changes with the text |
| `page.locator("form > button:nth-child(8)")` | breaks when anything moves; avoid |

## Waiting
The page changes a moment after a click, because the API must answer first. This is the main cause of **flaky** tests: tests that sometimes pass and sometimes fail with no change in the code.

- Actions wait by themselves: `click()` waits until the button is visible and enabled.
- `expect(...)` tries again until it is true, for up to 5 seconds.
- A plain `assert` looks **once**.

```python
assert portal.message.text_content() == "Claim #7 submitted"   # may look too early
expect(portal.message).to_contain_text("submitted")            # waits
```
Never use `time.sleep()` to fix a flaky test. It is slow every time and still too short sometimes.

## Page objects
`PortalPage` in `tests/web/pages.py` holds the locators and actions. The test reads like a user story:
```python
portal.login("customer1")
portal.submit_claim(1500, reason)
expect(portal.message).to_contain_text("submitted")
```
If the ID of the amount box changes, you repair one line, not twenty tests. In this project, **the page object knows how; the test decides what is right.** So assertions stay in the tests.

## Prepare with the API, check with the UI
To test "the adjuster approves a claim", you need a claim. Making it through the UI takes longer and can fail for unrelated reasons. `test_adjuster_can_approve_a_claim` uses `new_claim_id`, which calls the API. The browser is used only for what is being tested.

## When a test fails
```powershell
.venv\Scripts\python -m pytest tests/web --headed --slowmo 500        # watch it slowly
.venv\Scripts\python -m pytest tests/web --tracing retain-on-failure  # record failures
.venv\Scripts\python -m playwright show-trace test-results\<folder>\trace.zip
```
A **trace** is a recording of every step, with the page before and after, and the network traffic. Ask in this order: did the test act on the right element? What did the API answer? Did the page show that answer?

`.venv\Scripts\python -m playwright codegen http://127.0.0.1:8000` writes code while you click. Use it to discover locators, then move them into the page object.

Next: `practice.md`.
