from unittest.mock import patch

from bank_app.app import app


def test_empty_collection():
    with patch("bank_app.database.get_all_banks", return_value=[]):
        response = app.test_client().get("/api/banks")

    assert response.status_code == 200
    assert response.get_json() == []


def test_list_banks_returns_public_fields():
    first = {"id": 1, "name": "Alpha", "location": "Αθήνα"}
    second = {"id": 3, "name": "Beta", "location": "Patras"}
    rows = [{**first, "internal": True}, second]
    with patch("bank_app.database.get_all_banks", return_value=rows):
        response = app.test_client().get("/api/banks")

    assert response.status_code == 200
    assert response.get_json() == [first, second]


def test_get_bank_by_id():
    bank = {"id": 42, "name": "Alpha", "location": "Αθήνα"}
    with patch("bank_app.database.get_bank", return_value=bank) as lookup:
        response = app.test_client().get("/api/banks/42")

    lookup.assert_called_once_with(bank_id=42)
    assert response.status_code == 200
    assert response.get_json() == bank


def test_missing_bank():
    with patch("bank_app.database.get_bank", return_value=None):
        response = app.test_client().get("/api/banks/42")

    assert response.status_code == 404
    assert response.get_json() == {"errors": {"id": "Bank not found."}}
