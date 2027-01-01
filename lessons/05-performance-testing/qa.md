# 05 questions

**What is the difference between load, stress, spike and soak testing?**
Load: the expected number of users. Stress: more and more until it breaks, to learn where and how. Spike: a sudden crowd, and whether it recovers. Soak: normal load for a long time, to find leaks.

**Why p95 and not the average?**
The average hides slow requests. p95 tells you what the slowest 5% begin to experience.

**How do you decide the number of users?**
From real numbers: users in the busiest hour, and how often each one clicks. If there are none, I agree on an assumption with the business and write it down. In this project the numbers are assumptions.

**What is correlation?**
Taking a value from one answer and using it in a later request. Here, the token from the login.

**Why run JMeter without its window?**
The window uses memory and processor time that disturb the measurement. It is for building and debugging the plan.

**Tell me about a performance bug you found.**
Use PERF-1 and PERF-2: what you ran, what you saw, how you found the cause, and how you proved it. Say it in your own words, after you have repeated the run yourself.

**The load test passed. Is the system fine?**
Only for this load, this data and this machine. I would also check that the data is right, and ask how the test environment differs from production.

**Response time goes up but the processor is not busy. What do you suspect?**
Waiting: for a lock, for a database connection, or for another service.

## Explain it to a junior
A restaurant is good with two guests. A load test fills it on a normal Friday. A stress test keeps letting people in until the kitchen stops. A spike is a bus arriving. A soak test is staying open all weekend. And at the end we still check that everyone got the dish they ordered.
