import uuid

import pytest
from playwright.sync_api import Page, expect

from tests.web.pages import PortalPage

pytestmark = pytest.mark.regression  # every test in this file; see lessons/11-test-tags


@pytest.fixture
def portal(page: Page, base_url) -> PortalPage:
    return PortalPage(page, base_url).open()


@pytest.mark.smoke
@pytest.mark.tc("TC-WEB-001")
def test_customer_can_log_in(portal):
    portal.login("customer1")
    expect(portal.welcome).to_contain_text("customer1")
    expect(portal.page.get_by_test_id("claim-form")).to_be_visible()


@pytest.mark.tc("TC-WEB-002")
def test_wrong_password_shows_an_error_and_stays_on_login(portal):
    portal.login("customer1", "wrong-password")
    expect(portal.login_error).to_contain_text("Invalid username or password")
    expect(portal.page.get_by_test_id("login-form")).to_be_visible()


@pytest.mark.smoke
@pytest.mark.tc("TC-WEB-003")
def test_customer_submits_a_claim_and_sees_it_pending(portal):
    reason = f"web-{uuid.uuid4()}"
    portal.login("customer1")
    portal.submit_claim(1500, reason)

    expect(portal.message).to_contain_text("submitted")
    row = portal.rows_with_text(reason)
    expect(row).to_have_count(1)
    expect(row).to_contain_text("PENDING")
    expect(row).to_contain_text("1500")


@pytest.mark.tc("TC-WEB-004")
@pytest.mark.parametrize("amount", ["abc", "0", "-5", ""])
def test_invalid_amount_shows_a_validation_message(portal, amount):
    portal.login("customer1")
    portal.submit_claim(amount, "invalid amount")
    expect(portal.message).to_contain_text("whole number greater than 0")


@pytest.mark.sanity
@pytest.mark.tc("TC-WEB-005")
def test_amount_over_the_limit_shows_the_server_error(portal):
    portal.login("customer1")
    portal.submit_claim(5001, "too much")
    expect(portal.message).to_contain_text("exceeds the coverage limit")


@pytest.mark.tc("TC-WEB-006")
def test_double_click_on_submit_creates_only_one_claim(portal):
    reason = f"web-{uuid.uuid4()}"
    portal.login("customer1")
    portal.fill_claim(300, reason)
    portal.page.get_by_test_id("submit-claim").dblclick()

    expect(portal.message).to_contain_text("submitted")
    expect(portal.rows_with_text(reason)).to_have_count(1)


@pytest.mark.sanity
@pytest.mark.tc("TC-WEB-007")
def test_adjuster_can_approve_a_claim(portal, new_claim_id):
    portal.login("adjuster1")
    expect(portal.row(new_claim_id)).to_be_visible()

    portal.page.get_by_test_id(f"approve-{new_claim_id}").click()

    expect(portal.status(new_claim_id)).to_have_text("APPROVED")
    expect(portal.page.get_by_test_id(f"approve-{new_claim_id}")).to_have_count(0)


@pytest.mark.tc("TC-WEB-008")
def test_customer_does_not_see_decision_buttons(portal, new_claim_id):
    portal.login("customer1")
    expect(portal.row(new_claim_id)).to_be_visible()
    expect(portal.page.get_by_test_id(f"approve-{new_claim_id}")).to_have_count(0)
    expect(portal.page.get_by_test_id(f"reject-{new_claim_id}")).to_have_count(0)


@pytest.mark.tc("TC-WEB-009")
def test_logout_returns_to_the_login_form(portal):
    portal.login("customer1")
    portal.page.get_by_test_id("logout-button").click()
    expect(portal.page.get_by_test_id("login-form")).to_be_visible()
