"""End-to-end (E2E) tests: a whole user journey, checked in all three layers.

WHAT: each test follows a real person through several features.
        UI   do what the user does, and check what they see
        API  ask the server for the result, without the page in between
        DB   check what was really stored

WHY:  the other tests check each part alone. These check that the parts work TOGETHER.
      For example, the page could send the wrong policy number. The page would look fine and
      the API would do what it was asked, but the claim would be on the wrong policy.

WHY ONLY A FEW: they are slow, and a failure can have many causes. Rules and limits belong in
      tests/api. Add a journey here only if a failure between the parts would be expensive.

HOW TO READ A FAILURE: every check after the first failure is skipped, so look at which STEP failed.
      UI step failed:          look at the page and its request (Network tab)
      UI passed, API failed:   the page shows something the server does not agree with
      API passed, DB failed:   the server says one thing and stored another
"""
import pytest
import requests
from playwright.sync_api import expect

from tests.helpers import unique
from tests.web.pages import PortalPage

pytestmark = pytest.mark.regression

CUSTOMER_ID = 1  # seeded user customer1
ADJUSTER_ID = 3  # seeded user adjuster1


@pytest.fixture
def portal(page, base_url):
    return PortalPage(page, base_url).open()


@pytest.mark.sanity
@pytest.mark.tc("TC-E2E-001")
def test_claim_is_submitted_approved_and_paid(portal, base_url, auth_headers, db):
    """The most important journey: the customer gets the right money, once."""
    reason = unique("e2e-paid")

    # STEP 1, UI: the customer submits a claim
    portal.login("customer1")
    portal.submit_claim(1750, reason)
    expect(portal.message).to_contain_text("submitted")
    claim_id = portal.submitted_claim_id()
    portal.logout()

    # STEP 2, UI: the adjuster approves and pays it
    portal.login("adjuster1")
    portal.approve(claim_id)
    expect(portal.status(claim_id)).to_have_text("APPROVED")
    portal.open_claim(claim_id)
    portal.pay_button.click()
    expect(portal.claim_message).to_have_text("RM 1750 paid")

    # STEP 3, API: the customer's own view agrees with the adjuster's screen
    claim = requests.get(f"{base_url}/claims/{claim_id}", headers=auth_headers).json()
    assert (claim["status"], claim["amount"], claim["reason"]) == ("APPROVED", 1750, reason)

    # STEP 4, DB: exactly one payment, with the right amount, made by the right person
    payments = db.execute(
        "SELECT amount, paid_by FROM payments WHERE claim_id = :i", {"i": claim_id}
    ).all()
    assert [tuple(row) for row in payments] == [(1750, ADJUSTER_ID)]


@pytest.mark.tc("TC-E2E-002")
def test_new_policy_can_be_bought_and_claimed(portal, base_url, auth_headers, db):
    """Two features meet: a policy bought on one page is used on the other."""
    reason = unique("e2e-policy")

    # STEP 1, UI: get a quote and buy
    portal.login("customer1")
    portal.open_policies()
    portal.get_quote("Home", age=40, coverage=3000)
    expect(portal.premium).to_have_text("30")  # 1% of 3000
    portal.buy_button.click()
    expect(portal.quote_message).to_contain_text("bought")
    policy_id = portal.bought_policy_id()

    # STEP 2, UI: claim on the NEW policy, not on the one that is selected by default
    portal.open_claims()
    portal.choose_policy(policy_id)
    portal.submit_claim(3000, reason)
    expect(portal.message).to_contain_text("submitted")
    claim_id = portal.submitted_claim_id()

    # STEP 3, API: the claim belongs to the new policy
    claim = requests.get(f"{base_url}/claims/{claim_id}", headers=auth_headers).json()
    assert claim["policy_id"] == policy_id

    # STEP 4, DB: follow the links from claim to policy to owner
    row = db.execute(
        "SELECT p.owner_id, p.product, p.annual_premium, c.amount "
        "FROM claims c JOIN policies p ON p.id = c.policy_id WHERE c.id = :i",
        {"i": claim_id},
    ).first()
    assert tuple(row) == (CUSTOMER_ID, "Home", 30, 3000)


@pytest.mark.tc("TC-E2E-003")
def test_rejected_claim_is_never_paid(portal, base_url, adjuster_headers, new_claim_id, db):
    """The unhappy journey: the customer sees the decision, and no money moves in any layer."""
    # STEP 1, UI: the adjuster rejects the claim, and the page offers no payment
    portal.login("adjuster1")
    portal.reject(new_claim_id)
    expect(portal.status(new_claim_id)).to_have_text("REJECTED")
    portal.open_claim(new_claim_id)
    expect(portal.history).to_contain_text("REJECTED")  # wait until the dialog has loaded
    expect(portal.pay_button).to_be_hidden()
    portal.close_claim()
    portal.logout()

    # STEP 2, UI: the customer sees the decision
    portal.login("customer1")
    expect(portal.status(new_claim_id)).to_have_text("REJECTED")

    # STEP 3, API: a hidden button is not protection, so try to pay without the page
    response = requests.post(f"{base_url}/claims/{new_claim_id}/payment", headers=adjuster_headers)
    assert response.status_code == 409

    # STEP 4, DB: no payment was stored
    paid = db.execute("SELECT COUNT(*) FROM payments WHERE claim_id = :i", {"i": new_claim_id})
    assert paid.scalar() == 0
