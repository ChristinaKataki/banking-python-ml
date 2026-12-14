"""SQL Server connections for the bank app."""

import os
from pathlib import Path

import pymssql
from dotenv import dotenv_values


ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


def get_connection():
    """Open a connection. Use 'with get_connection() as db' to close it on exit."""
    # Keep passwords literal and allow the shell to override local settings.
    settings = {**dotenv_values(ENV_FILE, interpolate=False), **os.environ}
    for key in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"):
        if not settings.get(key):
            raise ValueError(f"Set {key} in .env or the environment.")

    return pymssql.connect(
        server=settings["DB_HOST"],
        port=settings["DB_PORT"],
        database=settings["DB_NAME"],
        user=settings["DB_USER"],
        password=settings["DB_PASSWORD"],
        login_timeout=5,
    )


if __name__ == "__main__":
    # Check that the configured login can read the initialized table.
    with get_connection() as db, db.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM dbo.banks")
        print(f"Connected. Bank count: {cursor.fetchone()[0]}")
