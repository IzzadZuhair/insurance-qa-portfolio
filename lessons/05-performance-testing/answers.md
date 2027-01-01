# 05 answers

**1.**
1. In the **Statistics** table of the HTML report: `#Samples` and `FAIL`.
2. Read the p95 column. It is often `Login`, because there are few logins and the first ones arrive while the app is still warming up. A p95 from 15 samples is weak evidence.
3. Each user waits 1 to 3 seconds between requests, 2 seconds on average. So 15 users send about 15 / 2 = 7.5 requests per second. In general: users / (think time + response time). This is **Little's law**.

**2.**
1. The average is 572 ms. p50 is 100 ms (the fifth of ten). p90 is 900 ms (the ninth of ten).
2. A high percentile with the limit next to it: "9 of 10 requests take 900 ms or less; our limit is 500". The average hides that most users are fine and a few are not.
3. One solution:
```python
import math

def percentile(values, percent):
    ordered = sorted(values)
    position = math.ceil(len(ordered) * percent / 100)
    return ordered[position - 1]

def test_percentile():
    times = [80, 90, 90, 100, 100, 110, 120, 130, 900, 4000]
    assert percentile(times, 50) == 100
    assert percentile(times, 90) == 900
```
Tools calculate percentiles in slightly different ways, so small differences between two tools are normal.

**3.** See PERF-1 and PERF-2 in [docs/bugs](../../docs/bugs/README.md), and the numbers in [docs/performance-report.md](../../docs/performance-report.md). Your number of users may differ from ours, because your computer differs. The pattern should be the same: fast, and then suddenly nothing at all.

**4.**
1. 0%. Both 200 and 409 are valid answers.
2. The script compares the counts and the history in the database. Claims that were approved and also rejected break the business rule. A load test needs a check on the data, not only on speed.

**6.**
1. Most requests are fast and a few are very slow. Look for one slow kind of request, waiting for a lock or a connection, or one large customer. Split the results by request first.
2. Each user sends the next request at once, so far more requests arrive. That is a different test. It may be useful, but it no longer describes 200 people.
3. Usually not: it is slow, and shared machines give noisy times. Run a short one when the performance files change, and the big ones by hand, at night, or before a release. That is what `performance.yml` does for the short and the manual runs.
