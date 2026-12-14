"""Parse requests and return field errors before accessing SQL Server."""

from http import HTTPStatus
from typing import Annotated

from flask import request
from pydantic import Field, TypeAdapter, ValidationError
from werkzeug.exceptions import BadRequest

from bank_app.schemas import BankInput, format_validation_errors


# A URL contains a single ID, so validate it without a wrapper model.
bank_id_adapter = TypeAdapter(Annotated[int, Field(ge=1, le=2147483647)])


def parse_bank_id(value: str):
    """Return the integer ID or a Flask error response."""
    message = "Bank ID must be an integer between 1 and 2147483647."
    error = ({"errors": {"id": message}}, HTTPStatus.BAD_REQUEST)

    # Pydantic also accepts forms like "1.0" and "+1" as integers.
    if not value.isascii() or not value.isdecimal():
        return None, error

    try:
        return bank_id_adapter.validate_python(value), None
    except ValidationError:
        return None, error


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

    bank, errors = validate_bank(data)
    if errors:
        return None, ({"errors": errors}, HTTPStatus.BAD_REQUEST)

    return bank, None


def validate_bank(data: dict):
    """Apply the same field rules to JSON and browser forms."""
    try:
        return BankInput.model_validate(data), {}
    except ValidationError as error:
        return None, format_validation_errors(error)
