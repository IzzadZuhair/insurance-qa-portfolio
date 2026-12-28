# Performance tests (planned, week 5)

Tool: Apache JMeter. Run in CLI mode, not the GUI, to save memory:

    jmeter -n -t claims_load.jmx -l results.jtl -e -o report/

Planned scenarios:
1. Login then submit a claim: 100 users, 30 second ramp-up, 5 minutes. Assert status 201.
2. Parallel approve and reject on the same claims: look for 500 errors, deadlocks and wrong final states.
3. Read-heavy: `GET /claims` with 200 users.

Report: 95th percentile response time, error rate and throughput, with a one-page summary in `docs/`.
