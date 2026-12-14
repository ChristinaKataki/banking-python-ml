"""Browser pages and forms for bank records."""

from http import HTTPStatus

from flask import Blueprint, redirect, render_template, request, url_for

from bank_app import database
from bank_app.validation import parse_bank_id, validate_bank

web = Blueprint("web", __name__)


@web.get("/banks")
def banks_page():
    banks = database.get_all_banks()
    return render_template("banks.html", banks=banks)


@web.get("/banks/<raw_id>")
def bank_page(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return render_template("bank.html", bank=None), HTTPStatus.BAD_REQUEST

    bank = database.get_bank(bank_id=bank_id)
    if bank is None:
        return render_template("bank.html", bank=None), HTTPStatus.NOT_FOUND

    return render_template("bank.html", bank=bank)


@web.route("/banks/new", methods=["GET", "POST"])
def add_bank():
    if request.method == "GET":
        return render_template("bank_form.html", bank_id=None, values={}, errors={})

    values = request.form.to_dict()
    bank, errors = validate_bank(values)
    if errors:
        page = render_template("bank_form.html", bank_id=None, values=values, errors=errors)
        return page, HTTPStatus.BAD_REQUEST

    saved = database.create_bank(name=bank.name, location=bank.location)
    return redirect(url_for("web.bank_page", raw_id=saved["id"]), code=HTTPStatus.SEE_OTHER)


@web.route("/banks/<raw_id>/edit", methods=["GET", "POST"])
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

    return redirect(url_for("web.bank_page", raw_id=bank_id), code=HTTPStatus.SEE_OTHER)


@web.route("/banks/<raw_id>/delete", methods=["GET", "POST"])
def delete_bank(raw_id: str):
    bank_id, error = parse_bank_id(raw_id)
    if error:
        return render_template("bank.html", bank=None), HTTPStatus.BAD_REQUEST

    if request.method == "POST" and request.form.get("confirm") == "delete":
        deleted = database.delete_bank(bank_id=bank_id)
        if not deleted:
            return render_template("bank.html", bank=None), HTTPStatus.NOT_FOUND

        return redirect(url_for("web.banks_page"), code=HTTPStatus.SEE_OTHER)

    bank = database.get_bank(bank_id=bank_id)
    if bank is None:
        return render_template("bank.html", bank=None), HTTPStatus.NOT_FOUND

    return render_template("delete_bank.html", bank=bank)
