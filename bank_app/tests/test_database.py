import os
from importlib import reload
from unittest.mock import patch

import pytest

from bank_app import database


@patch.dict(os.environ, {}, clear=True)
def test_committed_settings_work_in_a_clean_shell():
    reload(database)
    with patch.object(database.pymssql, "connect") as connect:
        database.get_connection()
        connect.assert_called_once_with(
            server="127.0.0.1", port="1433", database="bank_management",
            user="sa", password="LocalSql!2026Demo", login_timeout=5,
        )


def test_shell_settings_override_local_defaults(monkeypatch):
    monkeypatch.setenv("DB_HOST", "test-server")
    monkeypatch.setenv("DB_PORT", "1434")
    monkeypatch.setenv("DB_NAME", "test")
    monkeypatch.setenv("DB_USER", "reader")
    monkeypatch.setenv("DB_PASSWORD", "example${DB_HOST}")
    reload(database)

    with patch.object(database.pymssql, "connect") as connect:
        database.get_connection()
        connect.assert_called_once_with(
            server="test-server", port="1434", database="test",
            user="reader", password="example${DB_HOST}", login_timeout=5,
        )


@pytest.mark.parametrize("key", ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"])
def test_connection_has_no_fallback_for_missing_settings(monkeypatch, key):
    monkeypatch.delenv(key)
    with pytest.raises(KeyError, match=key):
        database.get_connection()
