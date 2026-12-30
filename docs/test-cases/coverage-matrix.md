# Coverage matrix

Made by `python tools/export_test_cases.py`. Do not edit it by hand.

Each number is a count of test cases. A dash means there are none: ask whether that is a
decision or a gap. A high number is not proof of good coverage. See `feature-guide.md`.

| Feature | API | Database | Web UI | End to end | Smoke | Sanity | Regression |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims data and constraints | - | 10 | - | - | 1 | 2 | 10 |
| Concurrency (same moment) | 3 | - | - | - | - | 1 | 3 |
| Dashboard totals | 4 | 1 | 1 | - | - | 1 | 6 |
| Health and logout | 5 | - | 1 | - | 1 | 1 | 6 |
| History | 4 | 1 | - | - | - | 1 | 5 |
| Idempotency (retries) | 8 | - | - | - | - | 2 | 8 |
| Login, claims and decisions (API) | 26 | - | - | - | 3 | 8 | 26 |
| Login, claims and decisions (web) | - | - | 9 | - | 2 | 2 | 9 |
| Notes | 7 | 1 | 2 | - | - | 3 | 10 |
| Payments | 8 | 3 | 3 | - | - | 5 | 14 |
| Quotes and policies | 11 | 2 | 4 | - | 1 | 3 | 17 |
| Search, sort and pages | 9 | - | 3 | - | - | 4 | 12 |
| Whole journeys | - | - | - | 3 | - | 1 | 3 |
| **Total** | 85 | 18 | 23 | 3 | 8 | 34 | 129 |
