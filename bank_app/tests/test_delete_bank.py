from unittest.mock import patch

from bank_app.app import app


@patch("bank_app.database.delete_bank", return_value=True)
def test_delete_bank_returns_no_content(delete_bank):
    response = app.test_client().delete("/api/banks/7")

    delete_bank.assert_called_once_with(bank_id=7)
    assert response.status_code == 204
    assert response.data == b""


@patch("bank_app.database.delete_bank", return_value=False)
def test_delete_missing_bank(delete_bank):
    response = app.test_client().delete("/api/banks/7")

    delete_bank.assert_called_once_with(bank_id=7)
    assert response.status_code == 404
    assert response.get_json() == {"errors": {"id": "Bank not found."}}
