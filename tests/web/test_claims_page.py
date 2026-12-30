"""Search, pages, totals and the claim dialog in a real browser.

Data is prepared through the API (fast), and the browser does only the part under test.
"""
import pytest
import requests
from playwright.sync_api import expect

from tests.helpers import approve_claim, create_claim, pay_claim, unique

pytestmark = pytest.mark.regression


# ---------- search and pages ----------
@pytest.mark.sanity
@pytest.mark.tc("TC-SRCH-201")
def test_search_shows_only_matching_claims(base_url, auth_headers, customer):
    word = unique("find")
    create_claim(base_url, auth_headers, reason=word)
    customer.filter_claims(search=word)
    expect(customer.rows).to_have_count(1)
    expect(customer.rows).to_contain_text(word)


@pytest.mark.tc("TC-SRCH-202")
def test_no_match_tells_the_user(customer):
    customer.filter_claims(search=unique("nothing"))
    expect(customer.page.get_by_test_id("no-claims")).to_be_visible()
    expect(customer.rows).to_have_count(0)


@pytest.mark.tc("TC-SRCH-203")
def test_next_and_previous_page(base_url, auth_headers, customer):
    word = unique("page")
    for _ in range(11):  # one more than fits on a page: the boundary
        create_claim(base_url, auth_headers, reason=word)

    customer.filter_claims(search=word)
    expect(customer.page_info).to_have_text("Page 1 of 2 (11 claims)")
    expect(customer.rows).to_have_count(10)
    expect(customer.page.get_by_test_id("previous-page")).to_be_disabled()

    customer.page.get_by_test_id("next-page").click()
    expect(customer.rows).to_have_count(1)
    expect(customer.page.get_by_test_id("next-page")).to_be_disabled()


# ---------- one claim ----------
@pytest.mark.sanity
@pytest.mark.tc("TC-NOTE-201")
def test_customer_adds_a_note(customer, new_claim_id):
    customer.open_claim(new_claim_id)
    customer.add_note("Photo sent by email")
    expect(customer.notes).to_contain_text("Photo sent by email")
    expect(customer.claim_message).to_have_text("Note added")


@pytest.mark.tc("TC-NOTE-202")
def test_html_in_a_note_is_shown_as_text(customer, new_claim_id):
    # Cross-site scripting (XSS): if the page ran this, an attacker could act as the adjuster.
    attack = "<img src=x onerror=alert(1)>"
    customer.open_claim(new_claim_id)
    customer.add_note(attack)
    expect(customer.notes).to_contain_text(attack)
    expect(customer.notes.locator("img")).to_have_count(0)


@pytest.mark.sanity
@pytest.mark.tc("TC-PAY-201")
def test_adjuster_pays_an_approved_claim(base_url, adjuster_headers, new_claim_id, adjuster):
    approve_claim(base_url, adjuster_headers, new_claim_id)
    adjuster.open_claim(new_claim_id)
    adjuster.pay_button.click()
    expect(adjuster.claim_message).to_have_text("RM 100 paid")
    expect(adjuster.history).to_contain_text("PAID")
    expect(adjuster.pay_button).to_be_hidden()


@pytest.mark.tc("TC-PAY-202")
def test_no_pay_button_on_a_pending_claim(adjuster, new_claim_id):
    # new_claim_id is made after the login, so load the list again to see the claim.
    adjuster.filter_claims()
    adjuster.open_claim(new_claim_id)
    # Wait for something that IS there first. A hidden button proves nothing on an empty page.
    expect(adjuster.history).to_contain_text("SUBMITTED")
    expect(adjuster.pay_button).to_be_hidden()


@pytest.mark.tc("TC-PAY-203")
def test_paying_from_an_old_page_shows_the_reason(
    base_url, adjuster_headers, new_claim_id, adjuster
):
    # Two adjusters have the same claim open. The other one, here the API, pays first.
    approve_claim(base_url, adjuster_headers, new_claim_id)
    adjuster.open_claim(new_claim_id)
    expect(adjuster.pay_button).to_be_visible()
    pay_claim(base_url, adjuster_headers, new_claim_id)

    adjuster.pay_button.click()
    expect(adjuster.claim_message).to_have_text("Claim was already paid")


# ---------- totals and logout ----------
@pytest.mark.tc("TC-DASH-201")
def test_page_shows_the_same_total_as_the_api(base_url, auth_headers, customer):
    totals = requests.get(f"{base_url}/dashboard", headers=auth_headers).json()
    expect(customer.page.get_by_test_id("total-claims")).to_have_text(str(totals["total_claims"]))
    expect(customer.page.get_by_test_id("paid-amount")).to_have_text(str(totals["paid_amount"]))


@pytest.mark.tc("TC-SES-201")
def test_next_user_does_not_see_the_last_users_input(customer):
    customer.fill_claim(4321, "private reason")
    customer.page.get_by_test_id("logout-button").click()
    customer.login("customer2")
    expect(customer.welcome).to_contain_text("customer2")
    expect(customer.page.get_by_test_id("amount")).to_have_value("")
    expect(customer.page.get_by_test_id("reason")).to_have_value("")
