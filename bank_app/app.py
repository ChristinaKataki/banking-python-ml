"""Flask entry point for the bank management app."""

from http import HTTPStatus

from flask import Flask, redirect, render_template, request, url_for

from bank_app import database
from bank_app.schemas import BankResponse
from bank_app.validation import parse_bank_id, parse_bank_input, validate_bank

app = Flask(__name__)


@app.get("/health")
def health():
    """Confirm Flask can serve requests independently of SQL Server."""
    return {"status": "ok"}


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
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return error

    bank = database.get_bank(bank_id=bank_id)
    if bank is None:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return BankResponse.model_validate(bank).model_dump()


@app.put("/api/banks/<raw_id>")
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


@app.delete("/api/banks/<raw_id>")
def delete_bank(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return error

    deleted = database.delete_bank(bank_id=bank_id)
    if not deleted:
        return {"errors": {"id": "Bank not found."}}, HTTPStatus.NOT_FOUND

    return "", HTTPStatus.NO_CONTENT


@app.get("/banks")
def banks_page():
    banks = database.get_all_banks()
    return render_template("banks.html", banks=banks)


@app.get("/banks/<raw_id>")
def bank_page(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return render_template("bank.html", bank=None), HTTPStatus.BAD_REQUEST

    bank = database.get_bank(bank_id=bank_id)
    if bank is None:
        return render_template("bank.html", bank=None), HTTPStatus.NOT_FOUND

    return render_template("bank.html", bank=bank)


@app.route("/banks/new", methods=["GET", "POST"])
def add_bank():
    if request.method == "GET":
        return render_template("bank_form.html", bank_id=None, values={}, errors={})

    values = request.form.to_dict()
    bank, errors = validate_bank(values)
    if errors:
        page = render_template("bank_form.html", bank_id=None, values=values, errors=errors)
        return page, HTTPStatus.BAD_REQUEST

    saved = database.create_bank(name=bank.name, location=bank.location)
    return redirect(url_for("bank_page", raw_id=saved["id"]), code=HTTPStatus.SEE_OTHER)


@app.route("/banks/<raw_id>/edit", methods=["GET", "POST"])
def edit_bank(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return render_template("bank.html", bank=None), HTTPStatus.BAD_REQUEST

    if request.method == "GET":
        values = database.get_bank(bank_id=bank_id)
        if values is None:
            return render_template("bank.html", bank=None), HTTPStatus.NOT_FOUND

        return render_template("bank_form.html", bank_id=bank_id, values=values, errors={})

    values = request.form.to_dict()
    bank, errors = validate_bank(values)
    if errors:
        page = render_template("bank_form.html", bank_id=bank_id, values=values, errors=errors)
        return page, HTTPStatus.BAD_REQUEST

    saved = database.update_bank(bank_id=bank_id, name=bank.name, location=bank.location)
    if saved is None:
        return render_template("bank.html", bank=None), HTTPStatus.NOT_FOUND

    return redirect(url_for("bank_page", raw_id=bank_id), code=HTTPStatus.SEE_OTHER)
