from unittest.mock import patch

import pytest

from bank_app import database


@pytest.fixture(autouse=True)
def clear_database_settings(monkeypatch):
    for key in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"):
        monkeypatch.delenv(key, raising=False)


def test_local_defaults_work_without_configuration():
    with patch.object(database.pymssql, "connect") as connect:
        database.get_connection()
        connect.assert_called_once_with(
            server="127.0.0.1", port="1433", database="bank_management",
            user="sa", password="LocalSql!2026Demo", login_timeout=5,
        )


def test_other_servers_require_their_own_password(monkeypatch):
    monkeypatch.setenv("DB_USER", "reader")
    monkeypatch.setenv("DB_HOST", "test-server")
    with patch.object(database.pymssql, "connect") as connect:
        with pytest.raises(ValueError, match="DB_PASSWORD"):
            database.get_connection()
        connect.assert_not_called()


def test_shell_settings_override_local_defaults(monkeypatch):
    monkeypatch.setenv("DB_HOST", "test-server")
    monkeypatch.setenv("DB_PORT", "1434")
    monkeypatch.setenv("DB_NAME", "test")
    monkeypatch.setenv("DB_USER", "reader")
    monkeypatch.setenv("DB_PASSWORD", "example${DB_HOST}")

    with patch.object(database.pymssql, "connect") as connect:
        database.get_connection()
        connect.assert_called_once_with(
            server="test-server", port="1434", database="test",
            user="reader", password="example${DB_HOST}", login_timeout=5,
        )


def test_other_servers_do_not_default_to_admin(monkeypatch):
    monkeypatch.setenv("DB_HOST", "test-server")
    monkeypatch.setenv("DB_PASSWORD", "test-password")
    with pytest.raises(ValueError, match="DB_USER"):
        database.get_connection()


def test_custom_local_login_requires_its_own_password(monkeypatch):
    monkeypatch.setenv("DB_USER", "reader")
    with pytest.raises(ValueError, match="DB_PASSWORD"):
        database.get_connection()
