# Bugs

Record each defect as a GitHub Issue with the label `bug`, and summarise it here.

## Planted defects (`PLANTED_BUGS=1`)
| ID | Defect | Caught by |
| --- | --- | --- |
| PB-1 | Claims up to 1000 above the coverage limit are accepted | TC-API-013 |
| PB-2 | Approve and reject are not atomic, so two decisions on one claim can both succeed | TC-CON-001, TC-CON-002 |
| PB-3 | A customer aged exactly 60 pays the price of a 59-year-old | TC-POL-003 |
| PB-4 | A customer can read the notes on another customer's claim | TC-NOTE-002 |
| PB-5 | The dashboard counts pending claims as approved money | TC-DASH-001 |

To see them in the browser: `python tools/run_app.py --bugs`.

## Bug report template
- **Title:** short and specific
- **Environment:** build, database, browser
- **Steps to reproduce:** numbered, with data
- **Expected result:**
- **Actual result:**
- **Evidence:** log, screenshot, trace, failing test ID
- **Severity and priority:**
