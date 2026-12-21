"""Validation and access to the app-specific database and worker."""

from flask import current_app, request, abort
from database import connect


def database():
    return connect(current_app.config["DB"])


def monitor():
    return current_app.extensions["monitor"]


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, "Send a JSON object.")
    return data


def require(condition, message="Invalid input", status=400):
    if not condition:
        abort(status, message)


def integer(value):
    require(
        str(value).isascii()
        and str(value).isdigit()
        and len(str(value)) < 10
        and int(value) > 0,
        "Expected a positive integer.",
    )
    return int(value)
