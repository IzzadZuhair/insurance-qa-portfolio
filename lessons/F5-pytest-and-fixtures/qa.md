# F5 questions

**What is a fixture?**
A function that prepares something a test needs and cleans up afterwards. The test asks for it by naming it as a parameter.

**How do you choose the scope?**
Wide scope for things that are expensive and not changed, such as the server. Test scope for data the test changes.

**What is `conftest.py`?**
A file pytest loads automatically. Its fixtures and hooks are available to every test in that folder and below.

**Why must tests be independent?**
So that you can run one alone, in any order or in parallel, and so that one failure does not cause others.

**What is the difference between ERROR and FAILED?**
FAILED: the test raised an error while it ran, normally a false assertion. ERROR: setup or cleanup broke, so the test itself proved nothing.

**Why poll `/health` instead of sleeping for five seconds?**
A sleep is too long on a fast machine and too short on a slow one. Polling continues as soon as the API is ready and fails clearly if it never is.

## Explain it to a junior
Use a cooking show. The fixture is the assistant who puts chopped onions on the table before you start and cleans up afterwards. The oven is shared all day (session scope), but every dish gets fresh onions (test scope).
