from unittest.mock import patch

import pytest

from bank_app.app import app


def test_create_bank_returns_saved_row():
    saved = {"id": 42, "name": "O'Brien", "location": "Αθήνα"}
    with patch("bank_app.database.create_bank", return_value={**saved, "internal": True}) as create:
        response = app.test_client().post(
            "/api/banks", json={"name": " O'Brien ", "location": "Αθήνα"}
        )

    create.assert_called_once_with(name="O'Brien", location="Αθήνα")
    assert response.status_code == 201
    assert response.get_json() == saved


@pytest.mark.parametrize("payload", [
    {},
    [],
    {"name": "Bank"},
    {"location": "Athens"},
    {"name": "  ", "location": "Athens"},
    {"name": "Bank", "location": "\t"},
    {"name": 1, "location": "Athens"},
    {"name": "Bank", "location": None},
    {"name": "A" * 151, "location": "Athens"},
    {"name": "Bank", "location": "A" * 256},
    {"name": "🏦" * 76, "location": "Athens"},
])
def test_invalid_bank_skips_database(payload):
    with patch("bank_app.database.create_bank") as create:
        response = app.test_client().post("/api/banks", json=payload)

    assert response.status_code == 400
    assert response.get_json()["errors"]
    create.assert_not_called()


@pytest.mark.parametrize("content_type, status", [
    ("text/plain", 415),
    ("application/json", 400),
])
def test_invalid_request_body(content_type, status):
    response = app.test_client().post("/api/banks", data="{", content_type=content_type)
    assert response.status_code == status
    assert response.get_json()["errors"]["body"]


def test_reports_all_invalid_fields_without_echoing_values():
    payload = {"name": "  ", "location": 123, "id": 42}
    with patch("bank_app.database.create_bank") as create:
        response = app.test_client().post("/api/banks", json=payload)

    assert response.status_code == 400
    assert response.get_json() == {
        "errors": {
            "name": "String should have at least 1 character",
            "location": "Input should be a valid string",
            "id": "Extra inputs are not permitted",
        }
    }
    create.assert_not_called()


def test_unexpected_id_rejects_otherwise_valid_bank():
    with patch("bank_app.database.create_bank") as create:
        response = app.test_client().post(
            "/api/banks", json={"id": 42, "name": "Bank", "location": "Athens"}
        )

    assert response.status_code == 400
    assert set(response.get_json()["errors"]) == {"id"}
    create.assert_not_called()
