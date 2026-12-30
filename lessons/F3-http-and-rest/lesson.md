# F3: HTTP and REST

**After this lesson you can** read any request and response in this project, predict the status code, and call the API yourself from Python.

## A request and its response
```
POST /claims HTTP/1.1                          method and path
Authorization: Bearer 3f9a...                  headers: information about the request
Content-Type: application/json

{"policy_id": 1, "amount": 1200, "reason": "Windscreen"}      body
```
```
HTTP/1.1 201 Created                           status code
Content-Type: application/json

{"id": 7, "status": "PENDING", "amount": 1200, ...}
```

## Methods
| Method | Meaning | Here |
| --- | --- | --- |
| GET | read; must not change anything | `GET /claims`, `GET /claims/7` |
| POST | create, or perform an action | `POST /claims`, `POST /claims/7/approve` |
| PUT / PATCH | replace / change part | not used here |
| DELETE | remove | not used here |

**REST** is a style in which addresses name things (`/claims/7`) and the method says what to do with them.

## Status codes
The first digit gives the family: **2** worked, **3** go elsewhere, **4** the client made a mistake, **5** the server broke.

| Code | Meaning | When you see it here |
| --- | --- | --- |
| 200 | OK | reading, logging in, approving |
| 201 | Created | a new claim |
| 401 | I do not know who you are | missing or wrong token |
| 403 | I know you, but you may not | a customer tries to approve |
| 404 | not found | unknown claim, **or someone else's claim** |
| 409 | conflicts with the current state | the claim was already decided |
| 422 | the content is not acceptable | bad amount, expired policy |

Why is another customer's claim a 404 and not a 403? A 403 would confirm that the claim exists. The 404 gives nothing away.

A 500 is always worth reporting. Whatever the client sends, the server should not crash.

## Who are you? Tokens
HTTP forgets you after every request. So you log in once, receive a **token**, and send it in a header each time:
```
Authorization: Bearer <token>
```
**Authentication** asks who you are (401 if unknown). **Authorisation** asks what you may do (403 if not allowed).

## Calling the API from Python
```python
import requests

base_url = "http://127.0.0.1:8000"

login = requests.post(f"{base_url}/auth/login",
                      json={"username": "customer1", "password": "pass123"})
headers = {"Authorization": f"Bearer {login.json()['token']}"}

response = requests.post(f"{base_url}/claims",
                         json={"policy_id": 1, "amount": 1200, "reason": "Windscreen"},
                         headers=headers)
response.status_code        # 201
response.json()["status"]   # "PENDING"
```
`json=` turns the dict into JSON and sets the `Content-Type` header. `response.json()` turns the answer back into a dict or a list.

`requests` does **not** raise an error for a 404 or 422. You must check `status_code`. `response.raise_for_status()` raises an error for any 4xx or 5xx; the fixtures use it so that a broken setup stops at once.

Next: `practice.md`.
