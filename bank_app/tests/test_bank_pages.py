from unittest.mock import patch

from bank_app.app import app


def test_empty_directory():
    with patch("bank_app.database.get_all_banks", return_value=[]):
        response = app.test_client().get("/banks")

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert "No banks yet" in response.text
    assert "<table" not in response.text


def test_directory_uses_ids_for_links_and_escapes_saved_text():
    banks = [
        {"id": 2, "name": "<Bank>", "location": "Αθήνα"},
        {"id": 9, "name": "<Bank>", "location": "London"},
    ]
    with patch("bank_app.database.get_all_banks", return_value=banks):
        html = app.test_client().get("/banks").text

    assert html.index('href="/banks/2"') < html.index('href="/banks/9"')
    assert "Αθήνα" in html and "London" in html
    assert "&lt;Bank&gt;" in html and "<Bank>" not in html


def test_bank_page_links_back_to_directory():
    bank = {"id": 9, "name": "City Bank", "location": "London"}
    with patch("bank_app.database.get_bank", return_value=bank) as lookup:
        response = app.test_client().get("/banks/9")

    lookup.assert_called_once_with(bank_id=9)
    assert response.status_code == 200
    assert "City Bank" in response.text and "London" in response.text
    assert 'href="/banks"' in response.text


def test_missing_bank_has_a_way_back():
    with patch("bank_app.database.get_bank", return_value=None):
        response = app.test_client().get("/banks/9")

    assert response.status_code == 404
    assert "Bank not found" in response.text
    assert 'href="/banks"' in response.text


def test_invalid_link_skips_database():
    with patch("bank_app.database.get_bank") as lookup:
        response = app.test_client().get("/banks/abc")

    assert response.status_code == 400
    assert response.mimetype == "text/html"
    lookup.assert_not_called()
