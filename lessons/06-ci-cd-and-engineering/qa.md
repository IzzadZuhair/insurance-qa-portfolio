# 06 questions

**What is CI, and why does a tester care?**
Every change is built and tested automatically on a clean machine. Problems are found within minutes, while the change is small.

**Describe your pipeline.**
Three jobs in parallel: API, database and web tests on SQLite; API and database tests on PostgreSQL; and a job that switches on planted bugs and checks that the right tests fail. Reports are uploaded even when tests fail.

**A pipeline is red. What do you do first?**
Read the first failure and decide whether it is the product, the test or the environment. Then reproduce it locally.

**How do you treat a flaky test?**
As a defect. Find the cause, fix it, and if it blocks people meanwhile, set it aside visibly with a ticket. Do not leave it to be re-run forever.

**How would you design a framework from the beginning?**
Start with the risks and a few valuable tests. Then isolated data, settings from the environment, shared setup in fixtures, page objects for the UI, clear reports and CI early. Add layers only when repetition shows a need.

**What would you improve in this one?**
Two examples: run tests in parallel when the suite grows, and add contract checks so that a changed response shape is noticed. Be ready with your own.

## Explain it to a junior
CI is a colleague who downloads your change on a brand-new computer, runs every check and reports back, every time, without getting bored. The planted-bugs job is a fire drill: we set off a small, known fire to be sure that the alarm still rings.
