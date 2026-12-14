"""JSON endpoints for bank records."""

from http import HTTPStatus

from flask import Blueprint

from bank_app import database
from bank_app.schemas import BankResponse
from bank_app.validation import parse_bank_id, parse_bank_input

api = Blueprint("api", __name__, url_prefix="/api")


@api.post("/banks")
def create_bank():
    bank, error = parse_bank_input()
    if error:
        return error

    saved = database.create_bank(name=bank.name, location=bank.location)
    response = BankResponse.model_validate(saved)
    return response.model_dump(), HTTPStatus.CREATED


@api.get("/banks")
def list_banks():
    banks = database.get_all_banks()
    return [BankResponse.model_validate(bank).model_dump() for bank in banks]


@api.get("/banks/<raw_id>")
def get_bank(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return error

    bank = database.get_bank(bank_id=bank_id)
    if bank is None:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return BankResponse.model_validate(bank).model_dump()


@api.put("/banks/<raw_id>")
def update_bank(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return error

    bank, error = parse_bank_input()
    if error:
        return error

    updated = database.update_bank(
        bank_id=bank_id, name=bank.name, location=bank.location
    )
    if updated is None:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return BankResponse.model_validate(updated).model_dump()


@api.delete("/banks/<raw_id>")
def delete_bank(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return error

    deleted = database.delete_bank(bank_id=bank_id)
    if not deleted:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return "", HTTPStatus.NO_CONTENT
