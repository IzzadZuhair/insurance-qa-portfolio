"""Notes on a claim.

TECHNIQUE: a permission table. For each kind of user, write down who may read and who may write.

WHY A SENIOR TESTS THIS: notes hold private details. The claim itself may be protected while its
notes are not, because they have their own address. Test every address, not only the main one.
"""
import pytest
import requests

from tests.helpers import unique

pytestmark = pytest.mark.regression


def add_note(base_url, headers, claim_id, text):
    return requests.post(f"{base_url}/claims/{claim_id}/notes", json={"text": text}, headers=headers)


def read_notes(base_url, headers, claim_id):
    return requests.get(f"{base_url}/claims/{claim_id}/notes", headers=headers)


@pytest.mark.sanity
@pytest.mark.tc("TC-NOTE-001")
def test_customer_and_adjuster_can_talk(base_url, auth_headers, adjuster_headers, new_claim_id):
    assert add_note(base_url, auth_headers, new_claim_id, "Photo sent").status_code == 201
    assert add_note(base_url, adjuster_headers, new_claim_id, "Thank you").status_code == 201

    notes = read_notes(base_url, auth_headers, new_claim_id).json()
    assert [(note["by"], note["text"]) for note in notes] == [
        ("customer1", "Photo sent"),
        ("adjuster1", "Thank you"),
    ]


@pytest.mark.sanity
@pytest.mark.tc("TC-NOTE-002")
def test_another_customer_cannot_read_notes(base_url, customer2_headers, new_claim_id):
    assert read_notes(base_url, customer2_headers, new_claim_id).status_code == 404


@pytest.mark.tc("TC-NOTE-003")
def test_another_customer_cannot_write_notes(
    base_url, auth_headers, customer2_headers, new_claim_id
):
    assert add_note(base_url, customer2_headers, new_claim_id, "Hello").status_code == 404
    assert read_notes(base_url, auth_headers, new_claim_id).json() == []  # and nothing was saved


@pytest.mark.tc("TC-NOTE-004")
def test_notes_need_a_login(base_url, new_claim_id):
    assert read_notes(base_url, None, new_claim_id).status_code == 401
    assert add_note(base_url, None, new_claim_id, "Hello").status_code == 401


@pytest.mark.tc("TC-NOTE-005")
@pytest.mark.parametrize(
    "text, status",
    [("", 422), ("   ", 422), ("x", 201), ("x" * 500, 201), ("x" * 501, 422)],
    ids=["empty", "only spaces", "1 character", "500 characters", "501 characters"],
)
def test_note_length(base_url, auth_headers, new_claim_id, text, status):
    assert add_note(base_url, auth_headers, new_claim_id, text).status_code == status


@pytest.mark.tc("TC-NOTE-006")
@pytest.mark.parametrize("text", ["O'Brien; DROP TABLE claims", "车祸 😀", "<b>bold</b>"])
def test_special_characters_come_back_unchanged(base_url, auth_headers, new_claim_id, text):
    # Quotes test the SQL, other alphabets test the encoding, and tags test the storing of HTML.
    add_note(base_url, auth_headers, new_claim_id, text)
    assert read_notes(base_url, auth_headers, new_claim_id).json()[0]["text"] == text


@pytest.mark.tc("TC-NOTE-007")
def test_notes_on_an_unknown_claim(base_url, adjuster_headers):
    assert add_note(base_url, adjuster_headers, 999999, unique("note")).status_code == 404
