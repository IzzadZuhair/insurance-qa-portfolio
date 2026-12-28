"""Page object for the claims portal: tests read like user actions, locators live in one place."""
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

    def fill_claim(self, amount, reason):
        self.page.get_by_test_id("amount").fill(str(amount))
        self.page.get_by_test_id("reason").fill(reason)

    def submit_claim(self, amount, reason):
        self.fill_claim(amount, reason)
        self.page.get_by_test_id("submit-claim").click()

    @property
    def message(self):
        return self.page.get_by_test_id("message")

    @property
    def login_error(self):
        return self.page.get_by_test_id("login-error")

    @property
    def welcome(self):
        return self.page.get_by_test_id("welcome")

    def rows_with_text(self, text: str):
        return self.page.locator("tbody tr").filter(has_text=text)

    def row(self, claim_id: int):
        return self.page.get_by_test_id(f"claim-row-{claim_id}")

    def status(self, claim_id: int):
        return self.page.get_by_test_id(f"status-{claim_id}")
