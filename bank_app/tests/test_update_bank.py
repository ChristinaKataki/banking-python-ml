from unittest.mock import patch

import pytest

from bank_app.app import app


@patch("bank_app.database.update_bank")
def test_update_uses_url_id_and_trims_both_fields(update_bank):
    saved = {"id": 7, "name": "City Bank", "location": "Athens"}
    update_bank.return_value = saved

    response = app.test_client().put(
        "/api/banks/7", json={"name": " City Bank ", "location": " Athens "}
    )

    update_bank.assert_called_once_with(bank_id=7, name="City Bank", location="Athens")
    assert response.status_code == 200
    assert response.get_json() == saved


@patch("bank_app.database.update_bank", return_value=None)
def test_update_missing_bank(update_bank):
    response = app.test_client().put(
        "/api/banks/7", json={"name": "City Bank", "location": "Athens"}
    )

    assert response.status_code == 404
    assert response.get_json() == {"errors": {"id": "Bank not found."}}


@pytest.mark.parametrize(
    "payload, field",
    [
        ({"name": "City Bank"}, "location"),
        ({"name": " ", "location": "Athens"}, "name"),
        ({"id": 8, "name": "City Bank", "location": "Athens"}, "id"),
    ],
)
@patch("bank_app.database.update_bank")
def test_invalid_update_skips_database(update_bank, payload, field):
    response = app.test_client().put("/api/banks/7", json=payload)

    assert response.status_code == 400
    assert field in response.get_json()["errors"]
    update_bank.assert_not_called()
