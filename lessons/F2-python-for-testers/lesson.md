# F2: Python for testers

**After this lesson you can** read every line of `tests/api/test_auth.py` and write small functions of your own.

This is not all of Python. It is the part this repo uses.

## Values and names
```python
amount = 1200               # int: whole number
reason = "Windscreen"       # str: text
approved = False            # bool: True or False
decided_by = None           # None: "no value"
```

## Lists and dictionaries
A **list** holds things in order. A **dictionary** (dict) holds values by name. JSON from an API becomes exactly these two.
```python
claim = {"id": 7, "amount": 1200, "status": "PENDING"}
claim["amount"]             # 1200
claim["colour"]             # KeyError: there is no such key
claim.get("colour")         # None, no error

claims = [claim, {"id": 8, "amount": 50, "status": "APPROVED"}]
claims[0]["id"]             # 7; counting starts at 0
len(claims)                 # 2
```

## Decisions and loops
```python
for c in claims:
    if c["status"] == "PENDING":
        print(c["id"])
```
`=` gives a name to a value; `==` asks whether two values are equal. The spaces at the start of a line (**indentation**) decide what is inside the loop or the `if`.

A **list comprehension** is the same loop in one line. Read it as "the id, for each claim, if it is pending":
```python
pending_ids = [c["id"] for c in claims if c["status"] == "PENDING"]   # [7]
```

## Functions
```python
def total(claims, status="PENDING"):
    """Add up the amounts of claims with one status."""
    return sum(c["amount"] for c in claims if c["status"] == status)

total(claims)                      # 1200, uses the default status
total(claims, status="APPROVED")   # 50
```
`return` gives a value back to the caller. `print` only shows it on the screen. Without `return`, a function gives back `None`; this is a very common beginner bug.

## Text with values inside
```python
f"/claims/{claim['id']}/approve"   # "/claims/7/approve"
```
The `f` before the quotes makes `{...}` work.

## Classes
A **class** groups data with the functions that use it. An **object** is one thing made from the class.
```python
class LoginPage:
    def __init__(self, base_url):   # runs when an object is created
        self.base_url = base_url    # self = this particular object

    def address(self):
        return f"{self.base_url}/app/"

page = LoginPage("http://127.0.0.1:8000")
page.address()                      # "http://127.0.0.1:8000/app/"
```
`PortalPage` in `tests/web/pages.py` works in the same way.

## Imports
```python
import requests                          # use as requests.get(...)
from tests.web.pages import PortalPage   # use as PortalPage(...)
```

## Two more things you will see
- `{**auth_headers, "Idempotency-Key": key}` makes a new dict: everything in `auth_headers`, plus one more item.
- `@something` above a function is a **decorator**. It adds behaviour to the function below it. `@pytest.mark.tc("TC-API-001")` attaches a label; `@pytest.fixture` registers the function as a fixture.

## Reading an error
```
Traceback (most recent call last):
  File "demo.py", line 9, in <module>
    print(total(claims))
  File "demo.py", line 5, in total
    return sum(c["amout"] for c in claims)
KeyError: 'amout'
```
Read from the **bottom**: what went wrong (`KeyError: 'amout'`), then the line that did it. The lines above show who called it. Here, `amount` is misspelled.

| Error | Usually means |
| --- | --- |
| `KeyError` | that key is not in the dict |
| `TypeError` | wrong type, or wrong number of arguments |
| `AttributeError: 'NoneType'...` | something returned `None` and you used it |
| `IndentationError` | the spaces at the start of a line are wrong |
| `ModuleNotFoundError` | wrong Python or folder, or the package is not installed |

Next: `practice.md`.
