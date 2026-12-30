# 03 answers

```python
# file: tests/practice/test_03_web.py
import pytest
import requests
from playwright.sync_api import expect

from tests.web.pages import PortalPage


# 1
class AdjusterPage(PortalPage):
    def approve(self, claim_id):
        self.page.get_by_test_id(f"approve-{claim_id}").click()

    def reject(self, claim_id):
        self.page.get_by_test_id(f"reject-{claim_id}").click()


@pytest.fixture
def portal(page, base_url):
    return AdjusterPage(page, base_url).open()


# 2
def test_adjuster_can_reject_a_claim(portal, new_claim_id):
    portal.login("adjuster1")
    portal.reject(new_claim_id)
    expect(portal.status(new_claim_id)).to_have_text("REJECTED")
    expect(portal.row(new_claim_id).get_by_role("button")).to_have_count(0)


# 3
def test_failed_claim_keeps_the_entered_values(portal):
    portal.login("customer1")
    portal.submit_claim(5001, "Engine")
    expect(portal.message).to_contain_text("exceeds the coverage limit")
    expect(portal.page.get_by_test_id("amount")).to_have_value("5001")
    expect(portal.page.get_by_test_id("reason")).to_have_value("Engine")


# 4
def test_claim_form_is_hidden_after_switching_to_the_adjuster(portal):
    portal.login("customer1")
    expect(portal.page.get_by_test_id("claim-form")).to_be_visible()
    portal.page.get_by_test_id("logout-button").click()
    portal.login("adjuster1")
    expect(portal.welcome).to_contain_text("adjuster1")
    expect(portal.page.get_by_test_id("claim-form")).to_be_hidden()


# 6: a real defect, not fixed yet
@pytest.mark.xfail(strict=True, reason="the message is inside the claim form, hidden for adjusters")
def test_second_adjuster_is_told_the_claim_was_already_decided(
    portal, base_url, adjuster_headers, new_claim_id
):
    portal.login("adjuster1")
    expect(portal.row(new_claim_id)).to_be_visible()
    first = requests.post(f"{base_url}/claims/{new_claim_id}/approve", headers=adjuster_headers)
    assert first.status_code == 200

    portal.reject(new_claim_id)

    expect(portal.status(new_claim_id)).to_have_text("APPROVED")
    expect(portal.message).to_be_visible(timeout=2000)
```

**4.** Waiting for the welcome text matters. Straight after clicking login, the whole main area is still hidden, so "the form is hidden" would pass before the login had finished.

**5.** The result depends on your machine. The plain `assert` may read `PENDING` before the page has reloaded the table. Passing ten times only shows that it is fast enough today; a slow CI machine may differ.

**6.** The adjuster clicks **Reject**, the row changes to `APPROVED`, and **nothing explains why**. The API is right: it answers 409. The page also writes "Claim was already decided" into the `message` element. But that element is inside `<form id="claim-form">`, which is hidden for adjusters.

A check of the text alone, `expect(portal.message).to_contain_text("already decided")`, would **pass**, because hidden text is still in the page. Only `to_be_visible` finds the bug.

A fix is to move the `<p data-testid="message">` out of the form. Then the `xfail` test passes, `strict=True` turns that into a failure, and you remove the marker.
