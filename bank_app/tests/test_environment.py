"""Check the bank app dependencies without a running server or database."""

import pymssql
import requests
from flask import Flask, request


def test_sql_server_driver_loads():
    assert pymssql.get_dbversion()


def test_flask_reads_json_prepared_by_requests():
    app = Flask(__name__)
    bank = {"name": "Example Bank", "location": "Athens"}

    # Pass the prepared request directly to Flask so the test stays offline.
    prepared = requests.Request("POST", "http://localhost/", json=bank).prepare()
    with app.test_request_context(
        "/", method="POST", headers=dict(prepared.headers), data=prepared.body
    ):
        assert request.get_json() == bank
