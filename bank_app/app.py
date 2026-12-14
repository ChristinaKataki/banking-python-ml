"""Flask entry point for the bank management app."""

from flask import Flask

from bank_app.api import api
from bank_app.web import web

app = Flask(__name__)
app.register_blueprint(api)
app.register_blueprint(web)


@app.get("/health")
def health():
    """Confirm Flask can serve requests independently of SQL Server."""
    return {"status": "ok"}
