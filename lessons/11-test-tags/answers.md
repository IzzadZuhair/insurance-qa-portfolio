# 11 answers

**1.** The numbers grow as the project grows. Regression has every test, so it is always the largest and slowest.

**2.**
1. Smoke. Without login, nothing else can be used.
2. Regression only. It matters, but the feature still works without it.
3. Sanity. "Pay once" is one of the main rules of payments.
4. Regression only.
5. Smoke. Without tables, the build is dead.

**3.**

| Change | Smoke | Sanity | Regression |
| --- | --- | --- | --- |
| Motor rate 4 | fails | fails | fails |
| Senior age 61 | passes | fails | fails |
| Steps of 500 | passes | passes | fails |

The first fails in sanity because TC-POL-003 also uses Motor. The last row shows that a green smoke run means "alive", not "correct". Only regression noticed the mistake.

**4.**
```python
# file: tests/practice/test_11_tags.py
import pytest
import requests


@pytest.mark.smoke
def test_the_home_page_opens(base_url):
    assert requests.get(base_url).status_code == 200
```
With `somke`, pytest stops with `'somke' not found in markers configuration option`. The practice test needs no `tc` ID and so no regression tag.

**5.** Smoke is useful because it is small. If it grows, it becomes slow, it fails for minor reasons, and people start to ignore it. Important rules belong in sanity.
