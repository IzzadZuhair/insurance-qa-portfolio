# 03 questions

**What makes a UI test flaky, and how do you fix it?**
Usually timing, shared data or weak locators. Use assertions that wait, give each test its own data, and use stable locators. Find the cause; do not just run it again.

**What is the difference between `assert` and `expect`?**
`assert` checks once. `expect` on a locator keeps trying until the condition is true or the time is up.

**What is a page object, and what does it give you?**
A class that holds the locators and actions of a page. Tests are easier to read, and a change in the page is repaired in one place.

**How do you choose a locator?**
Something stable and meaningful: a test ID or an accessible role. Avoid positions and long CSS paths.

**Why create test data through the API in a UI test?**
It is faster and more reliable, and a failure then points at the behaviour being tested.

**How does Playwright compare with Selenium?**
Playwright waits automatically and includes tracing. Selenium is older, widely used and supports more languages and browsers, but you normally write explicit waits yourself. The design ideas, page objects and stable locators, are the same.

**A UI test fails only in CI. What do you do?**
Open the trace or screenshot, compare what the page showed with what the API answered, and look for differences in timing, screen size and data.

## Explain it to a junior
Waiting: "You ordered coffee. `sleep(3)` means you walk to the counter after exactly three minutes, whether it is ready or not. `expect` means you watch the counter and go as soon as it is there, and complain if it never comes."
