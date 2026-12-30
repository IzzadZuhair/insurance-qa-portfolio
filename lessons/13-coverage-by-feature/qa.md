# 13 questions

**How do you know that your coverage is good enough?**
I start with the risks and check that each has a test at the right layer. Then I name what is not covered and agree on it with the team.

**Is 100% code coverage good?**
It shows that every line ran, not that every result was checked. Low coverage is a warning; high coverage is not proof.

**What is commonly missed when a new feature is tested?**
Someone else's data with a valid login, side effects after a refusal, an old page, repeated requests, and the connection to other features.

**Would you test every case in the browser?**
No. Rules are tested through the API, stored data with SQL, and the browser only for what the user sees and does.

**You find a gap but there is no time. What do you do?**
I write it down with its risk, tell the team, and let them decide. A known gap is much better than a hidden one.

## Explain it to a junior
"You check the locks before a holiday. Counting ten checks says nothing if you checked the front door ten times. Go round the house once, and look at every way in."
