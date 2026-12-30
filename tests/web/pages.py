"""Page object for the claims portal: tests read like user actions, locators live in one place."""
import re

from playwright.sync_api import Page


class PortalPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open(self):
        self.page.goto(f"{self.base_url}/app/")
        return self

    def login(self, username: str, password: str = "pass123"):
        self.page.get_by_test_id("username").fill(username)
        self.page.get_by_test_id("password").fill(password)
        self.page.get_by_test_id("login-button").click()

    def logout(self):
        self.page.get_by_test_id("logout-button").click()

    def choose_policy(self, policy_id: int):
        self.page.get_by_test_id("policy-select").select_option(str(policy_id))

    def fill_claim(self, amount, reason):
        self.page.get_by_test_id("amount").fill(str(amount))
        self.page.get_by_test_id("reason").fill(reason)

    def submit_claim(self, amount, reason):
        self.fill_claim(amount, reason)
        self.page.get_by_test_id("submit-claim").click()

    @property
    def message(self):
        return self.page.get_by_test_id("message")

    def submitted_claim_id(self) -> int:
        """Read 7 from "Claim #7 submitted". Wait for the message in the test before calling this."""
        return int(re.search(r"#(\d+)", self.message.inner_text()).group(1))

    @property
    def login_error(self):
        return self.page.get_by_test_id("login-error")

    @property
    def welcome(self):
        return self.page.get_by_test_id("welcome")

    def rows_with_text(self, text: str):
        return self.page.get_by_test_id("claims").locator("tr").filter(has_text=text)

    def row(self, claim_id: int):
        return self.page.get_by_test_id(f"claim-row-{claim_id}")

    def status(self, claim_id: int):
        return self.page.get_by_test_id(f"status-{claim_id}")

    # ---------- decisions (adjuster) ----------
    def approve(self, claim_id: int):
        self.page.get_by_test_id(f"approve-{claim_id}").click()

    def reject(self, claim_id: int):
        self.page.get_by_test_id(f"reject-{claim_id}").click()

    # ---------- the claims table: search and pages ----------
    def filter_claims(self, search="", status="", sort="newest"):
        self.page.get_by_test_id("search").fill(search)
        self.page.get_by_test_id("status-filter").select_option(status)
        self.page.get_by_test_id("sort").select_option(sort)
        self.page.get_by_test_id("apply-filters").click()

    @property
    def rows(self):
        return self.page.get_by_test_id("claims").locator("tr")

    @property
    def page_info(self):
        return self.page.get_by_test_id("page-info")

    # ---------- one claim: the dialog ----------
    def open_claim(self, claim_id: int):
        self.page.get_by_test_id(f"open-claim-{claim_id}").click()

    def close_claim(self):
        self.page.get_by_test_id("close-claim").click()

    def add_note(self, text: str):
        self.page.get_by_test_id("note-text").fill(text)
        self.page.get_by_test_id("add-note").click()

    @property
    def claim_message(self):
        return self.page.get_by_test_id("claim-message")

    @property
    def notes(self):
        return self.page.get_by_test_id("notes")

    @property
    def history(self):
        return self.page.get_by_test_id("history")

    @property
    def pay_button(self):
        return self.page.get_by_test_id("pay-claim")

    # ---------- the policies page ----------
    def open_policies(self):
        self.page.get_by_test_id("tab-policies").click()

    def open_claims(self):
        self.page.get_by_test_id("tab-claims").click()

    def bought_policy_id(self) -> int:
        """Read 4 from "Policy #4 bought". Wait for the message in the test before calling this."""
        return int(re.search(r"#(\d+)", self.quote_message.inner_text()).group(1))

    def get_quote(self, product: str, age, coverage):
        self.page.get_by_test_id("product").select_option(product)
        self.page.get_by_test_id("age").fill(str(age))
        self.page.get_by_test_id("coverage").fill(str(coverage))
        self.page.get_by_test_id("get-quote").click()

    @property
    def premium(self):
        return self.page.get_by_test_id("premium")

    @property
    def buy_button(self):
        return self.page.get_by_test_id("buy-policy")

    @property
    def quote_message(self):
        return self.page.get_by_test_id("quote-message")
