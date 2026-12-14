"""Flask entry point for the bank management app."""

from http import HTTPStatus

from flask import Flask, request
from pydantic import ValidationError
from werkzeug.exceptions import BadRequest

from bank_app import database
from bank_app.schemas import BankInput, BankResponse, format_validation_errors

app = Flask(__name__)


def parse_bank_id(value: str) -> int | None:
    """Accept decimal IDs in the positive range of a SQL Server INT."""
    if not value.isascii() or not value.isdecimal():
        return None

    try:
        bank_id = int(value)
    except ValueError:
        # Python limits the number of digits it will convert.
        return None

    if 1 <= bank_id <= 2147483647:
        return bank_id
    return None


def invalid_bank_id():
    message = "Bank ID must be an integer between 1 and 2147483647."
    return {"errors": {"id": message}}, HTTPStatus.BAD_REQUEST


@app.get("/health")
def health():
    """Confirm Flask can serve requests independently of SQL Server."""
    return {"status": "ok"}


def parse_bank_input():
    """Return the validated input or a Flask error response for POST and PUT."""
    if not request.is_json:
        message = "Use Content-Type application/json."
        return None, ({"errors": {"body": message}}, HTTPStatus.UNSUPPORTED_MEDIA_TYPE)

    try:
        data = request.get_json()
    except BadRequest:
        return None, ({"errors": {"body": "Invalid JSON."}}, HTTPStatus.BAD_REQUEST)

    if not isinstance(data, dict):
        return None, ({"errors": {"body": "Expected a JSON object."}}, HTTPStatus.BAD_REQUEST)

    try:
        bank = BankInput.model_validate(data)
    except ValidationError as error:
        return None, ({"errors": format_validation_errors(error)}, HTTPStatus.BAD_REQUEST)

    return bank, None


@app.post("/api/banks")
def create_bank():
    bank, error = parse_bank_input()
    if error:
        return error

    saved = database.create_bank(name=bank.name, location=bank.location)
    response = BankResponse.model_validate(saved)
    return response.model_dump(), HTTPStatus.CREATED


@app.get("/api/banks")
def list_banks():
    banks = database.get_all_banks()
    return [BankResponse.model_validate(bank).model_dump() for bank in banks]


@app.get("/api/banks/<raw_id>")
def get_bank(raw_id: str):
    bank_id = parse_bank_id(raw_id)
    if bank_id is None:
        return invalid_bank_id()

    bank = database.get_bank(bank_id=bank_id)
    if bank is None:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return BankResponse.model_validate(bank).model_dump()


@app.put("/api/banks/<raw_id>")
def update_bank(raw_id: str):
    bank_id = parse_bank_id(raw_id)
    if bank_id is None:
        return invalid_bank_id()

    bank, error = parse_bank_input()
    if error:
        return error

    updated = database.update_bank(
        bank_id=bank_id, name=bank.name, location=bank.location
    )
    if updated is None:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return BankResponse.model_validate(updated).model_dump()


@app.delete("/api/banks/<raw_id>")
def delete_bank(raw_id: str):
    bank_id = parse_bank_id(raw_id)
    if bank_id is None:
        return invalid_bank_id()

    deleted = database.delete_bank(bank_id=bank_id)
    if not deleted:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return "", HTTPStatus.NO_CONTENT
