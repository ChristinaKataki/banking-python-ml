from unittest.mock import patch

import pytest

from bank_app import database


@pytest.fixture
def local_settings(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    monkeypatch.setattr(database, "ENV_FILE", path)
    for key in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"):
        monkeypatch.delenv(key, raising=False)
    path.write_text("DB_HOST=localhost\nDB_PORT=1433\nDB_NAME=test\nDB_USER=reader\n")
    return path


def test_missing_password_stops_before_login(local_settings):
    with patch.object(database.pymssql, "connect") as connect:
        with pytest.raises(ValueError, match="DB_PASSWORD"):
            database.get_connection()
        connect.assert_not_called()


def test_environment_overrides_file_and_password_stays_literal(local_settings, monkeypatch):
    with local_settings.open("a") as file:
        file.write("DB_PASSWORD='example${DB_HOST}'\n")
    monkeypatch.setenv("DB_HOST", "test-server")

    with patch.object(database.pymssql, "connect") as connect:
        database.get_connection()
        connect.assert_called_once_with(
            server="test-server", port="1433", database="test",
            user="reader", password="example${DB_HOST}", login_timeout=5,
        )
