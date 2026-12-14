"""Flask entry point for the bank management app."""

from flask import Flask, request

from bank_app import database

app = Flask(__name__)


@app.get("/health")
def health():
    """Confirm Flask can serve requests independently of SQL Server."""
    return {"status": "ok"}


def validate_bank(data):
    """Return the first field error, or None if both fields are valid."""
    for field, limit in (("name", 150), ("location", 255)):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            return f"{field} must be a non-empty string."

        # SQL Server measures NVARCHAR capacity in UTF-16 code units.
        try:
            length = len(value.strip().encode("utf-16-le")) // 2
        except UnicodeEncodeError:
            return f"{field} contains invalid Unicode."
        if length > limit:
            return f"{field} exceeds the limit of {limit} UTF-16 units."
    return None


@app.post("/api/banks")
def create_bank():
    if not request.is_json:
        return {"error": "Use Content-Type application/json."}, 415

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Expected a JSON object."}, 400

    error = validate_bank(data)
    if error:
        return {"error": error}, 400

    bank = database.create_bank(data["name"].strip(), data["location"].strip())
    return bank, 201
