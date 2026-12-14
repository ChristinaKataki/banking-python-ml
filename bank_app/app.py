"""Flask entry point for the bank management app."""

from http import HTTPStatus

from flask import Flask, request
from pydantic import ValidationError

from bank_app import database
from bank_app.schemas import BankInput, BankResponse, format_validation_errors

app = Flask(__name__)


@app.get("/health")
def health():
    """Confirm Flask can serve requests independently of SQL Server."""
    return {"status": "ok"}


@app.post("/api/banks")
def create_bank():
    if not request.is_json:
        message = "Use Content-Type application/json."
        return {"errors": {"body": message}}, HTTPStatus.UNSUPPORTED_MEDIA_TYPE

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"errors": {"body": "Expected a JSON object."}}, HTTPStatus.BAD_REQUEST

    try:
        bank = BankInput.model_validate(data)
    except ValidationError as error:
        return {"errors": format_validation_errors(error)}, HTTPStatus.BAD_REQUEST

    saved = database.create_bank(name=bank.name, location=bank.location)
    response = BankResponse.model_validate(saved)
    return response.model_dump(), HTTPStatus.CREATED


@app.get("/api/banks")
def list_banks():
    banks = database.get_all_banks()
    return [BankResponse.model_validate(bank).model_dump() for bank in banks]


@app.get("/api/banks/<int:bank_id>")
def get_bank(bank_id: int):
    bank = database.get_bank(bank_id=bank_id)
    if bank is None:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return BankResponse.model_validate(bank).model_dump()
