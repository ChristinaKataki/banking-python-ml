from unittest.mock import patch

import pytest

from bank_app.app import app


def test_add_bank_redirects_to_saved_record():
    client = app.test_client()
    assert "Add bank" in client.get("/banks/new").text
    with patch("bank_app.database.create_bank", return_value={"id": 7}) as create:
        response = client.post("/banks/new", data={"name": " City ", "location": " Athens "})

    create.assert_called_once_with(name="City", location="Athens")
    assert response.status_code == 303
    assert response.location == "/banks/7"


def test_edit_form_shows_saved_values_and_cancel_link():
    bank = {"id": 7, "name": "City", "location": "Athens"}
    with patch("bank_app.database.get_bank", return_value=bank):
        html = app.test_client().get("/banks/7/edit").text

    assert 'value="City"' in html
    assert 'value="Athens"' in html
    assert 'href="/banks/7"' in html


def test_edit_uses_url_id():
    with patch("bank_app.database.update_bank", return_value={"id": 7}) as update:
        response = app.test_client().post(
            "/banks/7/edit", data={"name": "City", "location": " Patras "}
        )

    update.assert_called_once_with(bank_id=7, name="City", location="Patras")
    assert response.status_code == 303
    assert response.location == "/banks/7"


@pytest.mark.parametrize("path", ["/banks/new", "/banks/7/edit"])
def test_failed_form_preserves_escaped_input_without_saving(path):
    with patch("bank_app.database.get_connection") as connect:
        response = app.test_client().post(path, data={"name": " <City> ", "location": " "})

    assert response.status_code == 400
    assert 'value=" &lt;City&gt; "' in response.text
    assert "Location is required." in response.text
    connect.assert_not_called()


def test_bank_removed_before_save():
    with patch("bank_app.database.update_bank", return_value=None):
        response = app.test_client().post(
            "/banks/7/edit", data={"name": "City", "location": "Athens"}
        )

    assert response.status_code == 404
    assert "Bank not found" in response.text


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_invalid_edit_id_skips_database(method):
    with patch("bank_app.database.get_connection") as connect:
        response = app.test_client().open(
            "/banks/abc/edit", method=method, data={"name": "City", "location": "Athens"}
        )

    assert response.status_code == 400
    assert "Bank not found" in response.text
    connect.assert_not_called()


def test_missing_bank_has_no_edit_form():
    with patch("bank_app.database.get_bank", return_value=None) as lookup:
        response = app.test_client().get("/banks/7/edit")

    lookup.assert_called_once_with(bank_id=7)
    assert response.status_code == 404
    assert "Bank not found" in response.text
    assert "<form" not in response.text
