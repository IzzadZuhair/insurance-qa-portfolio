"""Fixtures for the browser tests."""
import pytest

from tests.web.pages import PortalPage


@pytest.fixture
def customer(page, base_url):
    """The portal with customer1 logged in."""
    portal = PortalPage(page, base_url).open()
    portal.login("customer1")
    return portal


@pytest.fixture
def adjuster(page, base_url):
    """The portal with adjuster1 logged in."""
    portal = PortalPage(page, base_url).open()
    portal.login("adjuster1")
    return portal
