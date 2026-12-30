# 12 questions

**A user sees a wrong value on the page. How do you find the cause?**
I open Network and look at the request, then the response. Wrong request: the page. Right request and wrong response: the server, and I check the database next. Right response: the page shows it wrongly.

**Can you see the database in DevTools?**
No. The browser talks only to the server. I use a SQL tool, or an API that returns the data.

**How do you check a locator without running a test?**
In the Console with `document.querySelectorAll(...)`. It should find exactly one element.

**Why test the API if the page already refuses bad input?**
Anyone can send a request without the page, for example from the Console.

**What do you attach to a bug report?**
Steps, expected and actual result, a screenshot, and the request with its response. I remove tokens and passwords first.

## Explain it to a junior
"A restaurant: the page is the waiter, the API is the kitchen, the database is the store room. If you get the wrong dish, look at the order slip first. That slip is the Network tab."
