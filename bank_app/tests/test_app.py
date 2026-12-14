from bank_app.app import app


def test_health():
    response = app.test_client().get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_bank_stylesheet_is_served():
    with app.test_client().get("/static/banks.css") as response:
        assert response.status_code == 200
        assert response.mimetype == "text/css"
        assert response.data
