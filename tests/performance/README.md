# Performance tests

Tool: Apache JMeter, started by `tools/run_load_test.py`. The script starts the app with a throwaway database, adds 2,000 claims, runs JMeter without its window, compares the numbers with the limits, and checks the database. Results of real runs: [docs/performance-report.md](../../docs/performance-report.md).

## The tests
| Name | Type | Question | Users | Time |
| --- | --- | --- | --- | --- |
| `quick` | check of the setup | Does everything run? | 15 | 30 s |
| `baseline` | baseline | How fast is it when nobody else is there? | 2 | 1 min |
| `load-submit` | load | Can 100 customers submit claims? | 100 | 5 min |
| `load-read` | load | Can 200 adjusters look at claims? | 200 | 2 min |
| `stress` | stress | At how many users does it become slow? | 0 to 400 | 2.5 min |
| `spike` | spike | 200 extra users arrive at once. Does it recover? | 20, then 220, then 20 | 1 min 40 s |
| `soak` | soak (endurance) | Does it get slower over time? | 30 | 10 min |
| `race` | concurrency | Approve and reject one claim at the same moment. Is there one winner? | 20 | a few seconds |

A real soak test runs for hours. Ten minutes shows only fast leaks.

## Limits
- p95 at most 500 ms, for each kind of request
- At most 1% errors. An answer after 10 seconds counts as an error, because the user has given up.
- Every claim confirmed with 201 is in the database, exactly once

`stress` has no speed limit, because its purpose is to find the limit. `spike` is judged on the last fifth of the run, after the extra users have left. The database rule counts in every test.

## Install once
1. Java 17 or newer. Check with `java -version`. On Windows: `winget install EclipseAdoptium.Temurin.21.JRE`
2. Download the JMeter 5.6.3 zip from <https://jmeter.apache.org/download_jmeter.cgi> and unzip it, for example to `C:\tools`.
3. Tell the script where it is, then open a new terminal:
   ```powershell
   setx JMETER_HOME C:\tools\apache-jmeter-5.6.3
   ```

## Run
```powershell
python tools/run_load_test.py quick
python tools/run_load_test.py race --bugs     # must fail: it finds planted bug PB-2
```
Open `reports/performance/quick/html/index.html` for the charts. `summary.md` has the numbers, and `server.log` has the errors of the app.

On a laptop with 8 GB, close the browser first and run one test at a time. The big tests also run on GitHub: **Actions > Performance > Run workflow**. That button appears once the workflow is on `main`.

## Look inside the test plan
Open JMeter with `jmeter.bat`, then open `claims_load.jmx`. Use the window only to read, edit and try with one or two users; it needs a lot of memory. To try it there, start the app with `python tools/run_app.py` first, because the plan uses port 8000 by default.

| File | What it does |
| --- | --- |
| `claims_load.jmx` | customers submit claims, adjusters read; used by every test except `race` |
| `decision_race.jmx` | 20 users wait for each other, then decide 10 claims at the same moment |
