# 05: Performance testing with JMeter

**After this lesson you can** choose the right type of performance test, read p95, throughput and error rate, and explain why a fast answer is not enough.

Needs lessons F3, 04 and 06. Install JMeter first: [tests/performance/README.md](../../tests/performance/README.md).

## The question is different
A functional test asks "is the answer right?" with one user. A performance test asks "is the answer still right, and fast enough, when many people ask at once?"

**Performance testing** is the whole family. **Load testing** is one member of it.

| Type | Question | Insurance example | Here |
| --- | --- | --- | --- |
| Baseline | How fast is it when it is quiet? | two users on a Sunday | `baseline` |
| Load | Does it cope with the expected number? | 200 adjusters on Monday morning | `load-read`, `load-submit` |
| Stress | Where does it break, and how? | add users until it does | `stress` |
| Spike | Does it survive a sudden crowd, and recover? | everyone claims after a flood | `spike` |
| Soak | Does it get slower over hours? | a memory leak | `soak` |

The `race` test is about correctness: two decisions on one claim at the same moment. It is the JMeter version of TC-CON-001.

## The three numbers
- **Response time**, as a percentile. **p95 = 300 ms** means 95 of 100 requests took 300 ms or less.
- **Throughput**: requests per second that the system handled.
- **Error rate**: the share of requests that failed or took too long.

Always read them together. A server that refuses everything can be very fast.

### Why not the average?
Nine answers take 100 ms and one takes 5,000 ms. The average is 590 ms, a time that nobody experienced. The median (p50) is 100 ms, and p95 shows the unhappy user: 5,000 ms.

## The words in a JMeter plan
| Element | In `claims_load.jmx` |
| --- | --- |
| Thread group | a group of users; one thread is one user |
| Ramp-up | the seconds until all users have arrived |
| Sampler | one request, such as `Submit claim` |
| Timer | think time: 1 to 3 seconds between clicks |
| Extractor | takes the token from the login answer, so that the next request can send it. This is called **correlation** |
| Assertion | the expected status code |
| `${__P(readers,1)}` | a setting from the command line, with 1 as the default |

Without think time, 100 threads behave like thousands of people.

## Limits come first
Write the limits before the first run. If you look at the results first, you will choose limits that pass. Ours: p95 at most 500 ms, errors at most 1%.

## Fast, but is it right?
JMeter sees status codes. It does not see the data. So `tools/run_load_test.py` counts the claims that were confirmed with 201 and counts the rows in the database. In `race` it checks that each claim has exactly one decision. Run `race --bugs`: every status code is valid and JMeter reports 0% errors, yet the test fails, because many claims were approved **and** rejected.

## Finding the cause
The stress test gives the symptom: at some number of users, the time jumps. Then you look for the thing that ran out:
1. In which part of the run did it start? Read the "Over time" table.
2. What does `server.log` say at that moment?
3. Which resource was full: processor, memory, threads, or database connections?
4. Change **one** thing and run the same test again.

Our tests found two real defects in this way, and step 4 showed which defect did what. Try exercise 3 before you read about it in [docs/bugs](../../docs/bugs/README.md).

## Be honest about the numbers
JMeter, the app and the database share one computer here, so they compete. These numbers compare one version of the app with another. They do not predict production.

Next: `practice.md`.
