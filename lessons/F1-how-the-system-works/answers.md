# F1 answers

**2.** Method `POST`, status `201`. Headers you may recognise: `Authorization: Bearer ...`, `Content-Type: application/json`, `Idempotency-Key`. The request body has `policy_id`, `amount` and `reason`. The response adds `id`, `status`, `decided_by` and `created_at`, which the server decides.

**3.** The amount and reason stay the same. The server added an ID and the status `PENDING`. After approval, the same row says `APPROVED`: the row was updated, not duplicated.

**4.**
1. `app/web/app.js`, in the `claim-form` submit handler.
2. `app/api/main.py`, in `create_claim`: `if body.amount > limit`.
3. `app/api/models.py`, in `Claim`: `CheckConstraint("amount > 0", ...)`. The API stops it earlier with `Field(gt=0)` in `ClaimIn`.

**5.** The web tests. Each one opens a browser page, loads it, fills in fields and waits for the screen to change.

**6.** The page check only protects people who use the page. Anyone can call the API directly, and a future mobile app would have its own screens. The API rule is the real gate, so it needs its own test.
