"""Minimal URL Shortener backend using Flask and SQLite."""

from __future__ import annotations

import secrets
import sqlite3
import string
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, jsonify, redirect, render_template, request

BASE62 = string.digits + string.ascii_lowercase + string.ascii_uppercase
DEFAULT_DB = Path(__file__).resolve().parent / "urls.db"


@contextmanager
def get_db(db_path: str | Path):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: str | Path) -> None:
    with get_db(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def normalize_url(raw_url: str) -> str | None:
    """Return a valid http/https URL, or None if invalid."""
    if not isinstance(raw_url, str):
        return None
    url = raw_url.strip()
    if not url or any(c.isspace() for c in url):
        return None
    if "://" not in url and ":" not in url.split("/")[0]:
        url = f"https://{url}"

    parsed = urlparse(url)
    host = parsed.hostname or ""
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    if "." not in host and host not in ("localhost", "127.0.0.1"):
        return None
    return url


def generate_code(length: int = 6) -> str:
    return "".join(secrets.choice(BASE62) for _ in range(length))


def create_app(db_path: str | Path = DEFAULT_DB) -> Flask:
    app = Flask(__name__)
    app.config["DB_PATH"] = str(db_path)
    init_db(app.config["DB_PATH"])

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/shorten")
    def shorten():
        url = normalize_url((request.get_json(silent=True) or {}).get("url", ""))
        if not url:
            return jsonify({"error": "Please enter a valid http/https URL."}), 400

        with get_db(app.config["DB_PATH"]) as conn:
            for _ in range(10):
                code = generate_code()
                try:
                    conn.execute(
                        "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
                        (code, url),
                    )
                    return jsonify({"short_code": code, "original_url": url, "clicks": 0}), 201
                except sqlite3.IntegrityError:
                    continue

        return jsonify({"error": "Could not generate a unique code."}), 500

    @app.get("/api/links")
    def links():
        with get_db(app.config["DB_PATH"]) as conn:
            rows = conn.execute(
                "SELECT short_code, original_url, clicks FROM urls ORDER BY id DESC LIMIT 20"
            ).fetchall()
        return jsonify({"links": [dict(row) for row in rows]}), 200

    @app.get("/<short_code>")
    def go(short_code: str):
        with get_db(app.config["DB_PATH"]) as conn:
            row = conn.execute(
                "SELECT original_url FROM urls WHERE short_code = ?",
                (short_code,),
            ).fetchone()
            if not row:
                return "Short link not found.", 404
            conn.execute(
                "UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?",
                (short_code,),
            )
        return redirect(row["original_url"], code=302)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
