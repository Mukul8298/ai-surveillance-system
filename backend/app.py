"""Application factory. Run a single local Flask process for one capture device."""

import secrets, sqlite3
from time import monotonic
from flask import Flask, request, abort, session
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from config import DB, ORIGINS
from database import initialize, connect, prune
from ai.camera import Monitor
from routes import auth, cameras, detection, events, analytics, settings


def create_app(path=DB):
    app = Flask(__name__)
    app.config.update(
        DB=path,
        SECRET_KEY=secrets.token_bytes(32),
        MAX_CONTENT_LENGTH=16384,
        SESSION_COOKIE_NAME="sentry_local",
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_HTTPONLY=True,
        TRUSTED_HOSTS=["localhost", "127.0.0.1"],
    )
    CORS(app, resources={r"/api/*": {"origins": ORIGINS}}, supports_credentials=True)
    initialize(path)
    app.extensions["monitor"] = Monitor(path)
    for module in (auth, cameras, detection, events, analytics, settings):
        app.register_blueprint(module.bp, url_prefix="/api")
    last_prune = monotonic()

    @app.before_request
    def protect():
        nonlocal last_prune
        if request.headers.get("Origin") and request.origin not in ORIGINS:
            abort(403, "Local dashboard only.")
        if request.method == "OPTIONS":
            return
        if request.method != "GET" and not request.is_json:
            abort(415, "Use application/json.")
        if request.endpoint not in ("health", "auth.login") and "email" not in session:
            abort(401, "Sign in to continue.")
        if monotonic() - last_prune > 3600:
            with connect(path) as db:
                prune(db)
            last_prune = monotonic()

    @app.after_request
    def private(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        return response

    @app.errorhandler(HTTPException)
    def error(exc):
        return {"error": exc.description}, exc.code

    @app.errorhandler(sqlite3.IntegrityError)
    def conflict(exc):
        return {"error": "Label or source already registered."}, 409

    @app.get("/api/health")
    def health():
        return {"ok": True}

    return app


if __name__ == "__main__":
    app = create_app()
    try:
        app.run(host="127.0.0.1", port=5050, threaded=True, debug=False)
    finally:
        app.extensions["monitor"].stop()
