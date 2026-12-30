"""The Policies page in a real browser.

All the prices are tested in tests/api/test_policies.py. Here we ask only what the API cannot
answer: does the page send the right values and show the answer?
"""
import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.regression


@pytest.mark.sanity
@pytest.mark.tc("TC-POL-201")
def test_customer_gets_a_quote_and_buys_the_policy(customer):
    customer.open_policies()
    customer.get_quote("Travel", age=30, coverage=8000)
    expect(customer.premium).to_have_text("400")

    customer.buy_button.click()

    expect(customer.quote_message).to_contain_text("bought")
    expect(customer.page.get_by_test_id("policies")).to_contain_text("RM 400 a year")


@pytest.mark.tc("TC-POL-202")
def test_changing_the_form_removes_the_old_price(customer):
    # Otherwise the customer sees one price and buys something else. Often missed.
    customer.open_policies()
    customer.get_quote("Motor", age=30, coverage=8000)
    expect(customer.buy_button).to_be_visible()
    customer.page.get_by_test_id("age").fill("70")
    expect(customer.buy_button).to_be_hidden()


@pytest.mark.tc("TC-POL-203")
@pytest.mark.parametrize("age, coverage", [("", "8000"), ("abc", "8000"), ("30", "")])
def test_missing_or_wrong_values_show_a_message(customer, age, coverage):
    customer.open_policies()
    customer.get_quote("Motor", age, coverage)
    expect(customer.quote_message).to_contain_text("whole numbers")
    expect(customer.buy_button).to_be_hidden()


@pytest.mark.tc("TC-POL-204")
def test_adjuster_sees_policies_but_no_quote_form(adjuster):
    adjuster.open_policies()
    expect(adjuster.page.get_by_test_id("policy-1")).to_be_visible()
    expect(adjuster.page.get_by_test_id("quote-form")).to_be_hidden()
