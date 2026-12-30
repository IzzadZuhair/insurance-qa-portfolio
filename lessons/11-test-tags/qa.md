# 11 questions

**What is the difference between smoke and sanity testing?**
Smoke is wide and shallow: does the build work at all? Sanity is narrow and a little deeper: does this feature work after a change? Teams use the words differently, so I ask.

**What is regression testing?**
Running existing tests again to check that a change did not break something that worked before.

**When does each run in your pipeline?**
Smoke first, because it fails fast. Then the full regression. Sanity is for a developer or tester who has just changed one feature.

**How do you choose smoke tests?**
Only the main path: log in, submit a claim, approve it, get a quote. If one fails, there is no point in going on.

**How do you keep a tag from being misspelled?**
List the tags in `pytest.ini` and use `--strict-markers`, so an unknown tag is an error.

## Explain it to a junior
"The electricity comes back after a power cut. Smoke: does a lamp turn on? Sanity: the kitchen was rewired, so I test the kitchen. Regression: I check every socket in the house."
