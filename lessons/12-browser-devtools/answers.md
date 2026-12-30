# 12 answers

**1.** Page: "Claim #… submitted" and `PENDING`. Network: `POST`, `201`, with `policy_id`, `amount` and `reason`. In `claims`: the same values, plus `status` and `created_at`, with `decided_by` NULL. In `claim_events`: `SUBMITTED` with `user_id` 1.

**2.**
```python
page.get_by_test_id("username")
page.get_by_test_id("status-filter")
page.get_by_test_id("next-page")
page.get_by_test_id("status-7")        # your claim number
page.get_by_test_id("paid-amount")
```

**3.** Only `5001`. The page stops `0` by itself and sends nothing. So the page test for `0` says nothing about the API, and you need an API test for `0` too (TC-API-012).

**4.** The API answers 422. The page's check was skipped, because you did not use the page. The database was never asked: the API refused first. This is why hiding a button or checking a form is not security.

**5.** The page says "Cannot reach the server", and the amount and reason are still in the form. After going online, the second try creates **one** claim. The page kept the same `Idempotency-Key`, so it is safe even if the first request had arrived.

**6.** The price should be 360 (3% of 10000 is 300, plus 20%). The buggy build shows 300. In Network the response also says 300, and the request was right, so the **server** is wrong. TC-POL-003 catches it.
