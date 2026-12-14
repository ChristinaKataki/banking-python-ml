from unittest.mock import patch

import pytest

from bank_app.app import app


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
@pytest.mark.parametrize("bank_id", ["abc", "-1", "0", "2147483648", "+1", "1.0", "1_0", "١"])
def test_invalid_id_skips_database(method, bank_id):
    with patch("bank_app.database.get_connection") as connect:
        response = app.test_client().open(
            f"/api/banks/{bank_id}", method=method, json={"name": "A", "location": "B"}
        )

    assert response.status_code == 400
    assert "integer" in response.get_json()["errors"]["id"]
    connect.assert_not_called()


@pytest.mark.parametrize("method, path", [("POST", "/api/banks"), ("PUT", "/api/banks/1")])
@pytest.mark.parametrize(
    "body, field, message",
    [
        ("{", "body", "Invalid JSON."),
        ("[]", "body", "Expected a JSON object."),
        ('{"name":" ", "location":"Athens"}', "name", "String should have at least 1 character"),
    ],
)
def test_invalid_input_skips_database(method, path, body, field, message):
    with patch("bank_app.database.get_connection") as connect:
        response = app.test_client().open(
            path, method=method, data=body, content_type="application/json"
        )

    assert response.status_code == 400
    assert response.get_json() == {"errors": {field: message}}
    connect.assert_not_called()


@pytest.mark.parametrize("raw_id, expected", [("001", 1), ("2147483647", 2147483647)])
def test_valid_id_reaches_database_as_integer(raw_id, expected):
    with patch("bank_app.database.get_bank", return_value=None) as lookup:
        response = app.test_client().get(f"/api/banks/{raw_id}")

    lookup.assert_called_once_with(bank_id=expected)
    assert response.status_code == 404


@pytest.mark.parametrize("method, path", [("POST", "/api/banks"), ("PUT", "/api/banks/1")])
def test_valid_json_with_wrong_content_type_skips_database(method, path):
    with patch("bank_app.database.get_connection") as connect:
        response = app.test_client().open(
            path,
            method=method,
            data='{"name":"City","location":"Athens"}',
            content_type="text/plain",
        )

    assert response.status_code == 415
    assert response.get_json() == {"errors": {"body": "Use Content-Type application/json."}}
    connect.assert_not_called()
