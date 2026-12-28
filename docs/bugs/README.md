# Bugs

Record each defect as a GitHub Issue with the label `bug`, and summarise it here.

## Planted defects (`PLANTED_BUGS=1`)
| ID | Defect | Caught by |
| --- | --- | --- |
| PB-1 | Claims up to 1000 above the coverage limit are accepted | TC-API-013 |
| PB-2 | Approve and reject are not atomic, so two decisions on one claim can both succeed | TC-CON-001, TC-CON-002 |

## Bug report template
- **Title:** short and specific
- **Environment:** build, database, browser
- **Steps to reproduce:** numbered, with data
- **Expected result:**
- **Actual result:**
- **Evidence:** log, screenshot, trace, failing test ID
- **Severity and priority:**
