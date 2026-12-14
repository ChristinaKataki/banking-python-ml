"""Flask entry point for the bank management app."""

from flask import Flask, request

from bank_app import database
from bank_app.validation import validate_bank

app = Flask(__name__)


@app.get("/health")
def health():
    """Confirm Flask can serve requests independently of SQL Server."""
    return {"status": "ok"}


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
