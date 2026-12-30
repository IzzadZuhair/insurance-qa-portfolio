"""Health and logout.

WHY A SENIOR TESTS THIS: most teams check that logout shows the login page. Few check that the
old token stops working. If it still works, a stolen token is useful for ever.
"""
import pytest
import requests

pytestmark = pytest.mark.regression


def login(base_url, username="customer1"):
    # A new login on purpose. Logging out the shared auth_headers would break the other tests.
    body = {"username": username, "password": "pass123"}
    token = requests.post(f"{base_url}/auth/login", json=body).json()["token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.smoke
@pytest.mark.tc("TC-SES-001")
def test_health_says_ok(base_url):
    response = requests.get(f"{base_url}/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.sanity
@pytest.mark.tc("TC-SES-002")
def test_token_stops_working_after_logout(base_url):
    headers = login(base_url)
    # Check that it works first. Otherwise a token that never worked would also pass this test.
    assert requests.get(f"{base_url}/claims", headers=headers).status_code == 200

    assert requests.post(f"{base_url}/auth/logout", headers=headers).status_code == 204

    assert requests.get(f"{base_url}/claims", headers=headers).status_code == 401


@pytest.mark.tc("TC-SES-003")
def test_logout_ends_only_this_session(base_url):
    laptop, phone = login(base_url), login(base_url)
    requests.post(f"{base_url}/auth/logout", headers=laptop)
    assert requests.get(f"{base_url}/claims", headers=phone).status_code == 200


@pytest.mark.tc("TC-SES-004")
def test_logout_without_a_token_is_refused(base_url):
    assert requests.post(f"{base_url}/auth/logout").status_code == 401


@pytest.mark.tc("TC-SES-005")
def test_database_viewer_is_switched_off_by_default(base_url):
    # It needs no login, so it must never be reachable on a normal server.
    assert requests.get(f"{base_url}/dev/tables").status_code == 404
