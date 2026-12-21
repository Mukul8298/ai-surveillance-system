"""Initialize one administrator from the terminal. Keep credentials out of source."""

import re
import click
from flask import Blueprint, session, request, abort
from werkzeug.security import generate_password_hash, check_password_hash
from routes.common import body, database, monitor, require

bp = Blueprint("auth", __name__)


def valid(email):
    return (
        isinstance(email, str)
        and len(email) <= 254
        and re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email)
    )


@bp.cli.command("init-admin")
@click.option("--email", prompt=True)
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
def init_admin(email, password):
    """Create the local administrator once."""
    if not valid(email) or not 12 <= len(password) <= 256:
        raise click.ClickException(
            "Enter a valid email and a 12 to 256 character password."
        )
    with database() as db:
        if db.execute("SELECT 1 FROM users").fetchone():
            raise click.ClickException("Administrator already initialized.")
        db.execute(
            "INSERT INTO users(name,email,password_hash) VALUES ('Administrator',?,?)",
            (email, generate_password_hash(password)),
        )
    click.echo("Administrator created.")


@bp.post("/auth/login")
def login():
    data = body()
    email, password = data.get("email"), data.get("password")
    require(
        valid(email) and isinstance(password, str) and 0 < len(password) <= 256,
        "Email and password required.",
    )
    with database() as db:
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    require(
        user and check_password_hash(user["password_hash"], password),
        "Invalid credentials.",
        401,
    )
    session.clear()
    session["email"] = user["email"]
    return {"email": user["email"]}


@bp.get("/auth/me")
def me():
    return {"email": session["email"]}


@bp.post("/auth/logout")
def logout():
    monitor().stop()
    session.clear()
    return {"ok": True}
