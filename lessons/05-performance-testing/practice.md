# 05 practice

Close other programs first, and run one test at a time.

## 1. Your first run (must do)
```powershell
.venv\Scripts\python tools/run_load_test.py quick
```
Before you start, write down your guess for the p95 of `List claims`. Then open `reports/performance/quick/html/index.html` and answer:
1. How many requests were sent, and how many failed?
2. Which request is the slowest at p95?
3. There are 15 users. Why are there fewer than 15 requests per second?

## 2. Percentiles by hand (must do)
Ten answers in ms: 80, 90, 90, 100, 100, 110, 120, 130, 900, 4000.
1. Work out the average, p50 and p90.
2. Your manager wants one number. Which one do you give, and why?
3. Write `percentile(values, percent)` in `tests/practice/test_percentile.py`, with a test that uses these values. Do not look at `tools/run_load_test.py` first.

## 3. Find the breaking point (must do)
Run `stress` on your computer, which uses SQLite. GitHub uses PostgreSQL, where the result can be different.
1. In which part of the run does it leave the limits? How many users are there?
2. What does `server.log` say?
3. Write a bug report with the template in `docs/bugs/README.md`. Only then compare it with the one that is there.

## 4. The test that JMeter would pass (must do)
```powershell
.venv\Scripts\python tools/run_load_test.py race --bugs
```
1. What error rate does JMeter report?
2. Why does the test fail anyway?

## 5. Change the plan
Open `claims_load.jmx` in the JMeter window. Add a request that opens one claim (`GET /claims/1`) to the group "Adjusters read claims". Check it with one user, save, and run `quick`. Is your request in the table?

## 6. Think
1. The average is 200 ms and the p95 is 3 seconds. What could be going on?
2. A colleague removes the think time "to test harder". What changes?
3. Should a load test block every pull request?

## Teach-back
Explain to a manager the difference between a load test and a stress test, without the words "thread" or "percentile".
