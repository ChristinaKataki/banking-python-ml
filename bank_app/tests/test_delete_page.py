from unittest.mock import patch

import pytest

from bank_app.app import app


@pytest.mark.parametrize("method", ["GET", "HEAD", "POST"])
def test_without_confirmation_bank_is_untouched(method):
    bank = {"id": 7, "name": "City Bank", "location": "Athens"}
    with patch("bank_app.database.get_bank", return_value=bank), patch(
        "bank_app.database.delete_bank"
    ) as delete:
        response = app.test_client().open("/banks/7/delete", method=method)

    delete.assert_not_called()
    assert response.status_code == 200
    if method != "HEAD":
        assert "City Bank" in response.text
        assert "Athens" in response.text
        assert "Bank ID 7" in response.text
        assert 'href="/banks/7">Cancel' in response.text


def test_confirm_deletes_only_the_requested_bank_and_redirects():
    with patch("bank_app.database.delete_bank", return_value=True) as delete:
        response = app.test_client().post("/banks/7/delete", data={"confirm": "delete"})

    delete.assert_called_once_with(bank_id=7)
    assert response.status_code == 303
    assert response.location == "/banks"


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_invalid_delete_id_skips_database(method):
    with patch("bank_app.database.get_connection") as connect:
        response = app.test_client().open(
            "/banks/abc/delete", method=method, data={"confirm": "delete"}
        )

    connect.assert_not_called()
    assert response.status_code == 400
    assert "Bank not found" in response.text


def test_bank_missing_before_or_after_confirmation():
    client = app.test_client()
    with patch("bank_app.database.get_bank", return_value=None):
        assert client.get("/banks/7/delete").status_code == 404

    with patch("bank_app.database.delete_bank", return_value=False):
        response = client.post("/banks/7/delete", data={"confirm": "delete"})

    assert response.status_code == 404
    assert "Bank not found" in response.text
