"""Search, filter, sort and pages on GET /claims.

TECHNIQUE: a small, known set of data. Three claims share one unique word, so we know exactly
what every search must return, however many claims other tests have made.

WHY A SENIOR TESTS THIS: a filter that hides too much looks normal. The user sees a tidy list and
never learns that a claim is missing. So check what is there AND what is not there.
"""
import pytest
import requests

from tests.helpers import approve_claim, create_claim, unique

pytestmark = pytest.mark.regression


def search(base_url, headers, **parameters):
    return requests.get(f"{base_url}/claims", params=parameters, headers=headers)


def amounts(response):
    return [claim["amount"] for claim in response.json()]


@pytest.fixture
def word(base_url, auth_headers, adjuster_headers):
    """Creates claims of 200, 300 and 100 (in that order). The 300 one is approved."""
    word = unique("search")
    create_claim(base_url, auth_headers, amount=200, reason=f"{word} first")
    approved = create_claim(base_url, auth_headers, amount=300, reason=f"{word} second")
    create_claim(base_url, auth_headers, amount=100, reason=f"{word} third")
    approve_claim(base_url, adjuster_headers, approved)
    return word


@pytest.mark.sanity
@pytest.mark.tc("TC-SRCH-001")
def test_search_returns_only_matching_claims(base_url, auth_headers, word):
    create_claim(base_url, auth_headers, reason="something else")
    response = search(base_url, auth_headers, search=word)
    assert amounts(response) == [100, 300, 200]  # newest first
    assert response.headers["X-Total-Count"] == "3"


@pytest.mark.tc("TC-SRCH-002")
def test_search_ignores_upper_and_lower_case(base_url, auth_headers, word):
    assert len(search(base_url, auth_headers, search=word.upper()).json()) == 3


@pytest.mark.tc("TC-SRCH-003")
def test_percent_sign_is_ordinary_text(base_url, auth_headers, word):
    # In SQL, % means "anything". If the app forgets that, this search returns every claim.
    create_claim(base_url, auth_headers, amount=50, reason=f"{word} 50% damaged")
    assert amounts(search(base_url, auth_headers, search="50% dam")).count(50) >= 1
    assert search(base_url, auth_headers, search=f"{word}%damaged").json() == []


@pytest.mark.tc("TC-SRCH-004")
def test_no_match_gives_an_empty_list_not_an_error(base_url, auth_headers):
    response = search(base_url, auth_headers, search=unique("nothing"))
    assert response.status_code == 200
    assert response.json() == []
    assert response.headers["X-Total-Count"] == "0"


@pytest.mark.tc("TC-SRCH-005")
@pytest.mark.parametrize(
    "status, expected", [("PENDING", [100, 200]), ("APPROVED", [300]), ("REJECTED", [])]
)
def test_status_and_search_work_together(base_url, auth_headers, word, status, expected):
    assert amounts(search(base_url, auth_headers, search=word, status=status)) == expected


@pytest.mark.tc("TC-SRCH-006")
@pytest.mark.parametrize(
    "sort, expected",
    [("newest", [100, 300, 200]), ("amount_high", [300, 200, 100]), ("amount_low", [100, 200, 300])],
)
def test_sorting(base_url, auth_headers, word, sort, expected):
    assert amounts(search(base_url, auth_headers, search=word, sort=sort)) == expected


@pytest.mark.sanity
@pytest.mark.tc("TC-SRCH-007")
def test_pages_together_show_every_claim_once(base_url, auth_headers, word):
    # The usual paging bugs: a claim appears on two pages, or falls between them.
    pages = [
        search(base_url, auth_headers, search=word, page=number, page_size=2) for number in (1, 2, 3)
    ]
    assert [amounts(page) for page in pages] == [[100, 300], [200], []]
    assert pages[0].headers["X-Total-Count"] == "3"  # the total, not the size of this page


@pytest.mark.tc("TC-SRCH-008")
@pytest.mark.parametrize(
    "wrong",
    [{"page": 0}, {"page_size": 0}, {"page_size": 101}, {"status": "LOST"}, {"sort": "colour"}],
    ids=str,
)
def test_invalid_parameters_are_refused(base_url, auth_headers, wrong):
    assert search(base_url, auth_headers, **wrong).status_code == 422


@pytest.mark.sanity
@pytest.mark.tc("TC-SRCH-009")
def test_search_never_shows_another_customers_claims(base_url, customer2_headers, word):
    # A new way to read data needs its own permission test. This one is often forgotten.
    response = search(base_url, customer2_headers, search=word)
    assert response.json() == []
    assert response.headers["X-Total-Count"] == "0"  # even the number would give something away
