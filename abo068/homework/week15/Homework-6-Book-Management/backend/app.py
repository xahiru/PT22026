"""Shelfwise REST API — an online book management backend.

Flask + PyMySQL, served by Gunicorn. The MySQL schema and demo rows are
created by database/init.sql on the first database start.
"""
from __future__ import annotations

import os
import re
from datetime import datetime
from typing import Any

import pymysql
from flask import Flask, g, jsonify, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
app.json.sort_keys = False

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "book_app"),
    "password": os.getenv("DB_PASSWORD", "book_pass"),
    "database": os.getenv("DB_NAME", "book_db"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
    "connect_timeout": 5,
}

BOOK_COLUMNS = (
    "id, title, author, isbn, category, publication_year, "
    "copies_total, copies_available, created_at, updated_at"
)

SORT_OPTIONS = {
    "title": "title ASC, id ASC",
    "author": "author ASC, title ASC",
    "year": "publication_year DESC, title ASC",
    "recent": "created_at DESC, id DESC",
}

MAX_COPIES = 100


def get_db():
    """Open one connection per request and reuse it for that request."""
    if "db" not in g:
        g.db = pymysql.connect(**DB_CONFIG)
    return g.db


@app.teardown_appcontext
def close_db(_exception):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def serialize_book(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": int(row["id"]),
        "title": row["title"],
        "author": row["author"],
        "isbn": row["isbn"],
        "category": row["category"],
        "publication_year": int(row["publication_year"]),
        "copies_total": int(row["copies_total"]),
        "copies_available": int(row["copies_available"]),
        "created_at": row["created_at"].isoformat() if row["created_at"] else None,
        "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
    }


def fetch_book(book_id: int) -> dict[str, Any] | None:
    with get_db().cursor() as cursor:
        cursor.execute(f"SELECT {BOOK_COLUMNS} FROM books WHERE id = %s", (book_id,))
        row = cursor.fetchone()
    return serialize_book(row) if row else None


def normalize_isbn(raw_value: Any) -> str:
    """Remove separators and validate an ISBN-10 or ISBN-13 value."""
    value = re.sub(r"[\s-]+", "", str(raw_value or "")).upper()
    if re.fullmatch(r"\d{9}[\dX]", value) or re.fullmatch(r"\d{13}", value):
        return value
    raise ValueError("Enter a valid ISBN-10 or ISBN-13 (digits, with optional hyphens).")


def parse_integer(value: Any, minimum: int, maximum: int) -> int | None:
    if value is None or isinstance(value, bool) or str(value).strip() == "":
        return None
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        return None
    if number < minimum or number > maximum:
        return None
    return number


def validate_book(payload: dict[str, Any], current_id: int | None = None) -> tuple[dict[str, Any], dict[str, str]]:
    """Validate and normalise a create/update payload."""
    errors: dict[str, str] = {}
    cleaned: dict[str, Any] = {}

    def cleaned_text(field: str, label: str, max_length: int) -> str:
        value = str(payload.get(field) or "").strip()
        if not value:
            errors[field] = f"{label} is required."
        elif len(value) > max_length:
            errors[field] = f"{label} must be {max_length} characters or fewer."
        else:
            cleaned[field] = value
        return value

    cleaned_text("title", "Title", 200)
    cleaned_text("author", "Author", 150)
    cleaned_text("category", "Category", 80)

    raw_isbn = payload.get("isbn")
    if raw_isbn is None or str(raw_isbn).strip() == "":
        errors["isbn"] = "ISBN is required."
    else:
        try:
            cleaned["isbn"] = normalize_isbn(raw_isbn)
        except ValueError as exception:
            errors["isbn"] = str(exception)

    current_year = datetime.now().year + 1
    year = parse_integer(payload.get("publication_year"), 1000, current_year)
    if year is None:
        errors["publication_year"] = f"Publication year must be between 1000 and {current_year}."
    else:
        cleaned["publication_year"] = year

    total = parse_integer(payload.get("copies_total"), 1, MAX_COPIES)
    if total is None:
        errors["copies_total"] = f"Total copies must be between 1 and {MAX_COPIES}."
    else:
        cleaned["copies_total"] = total

    available_raw = payload.get("copies_available")
    if available_raw is None or str(available_raw).strip() == "":
        if current_id is None and total is not None:
            cleaned["copies_available"] = total
        else:
            errors["copies_available"] = "Available copies is required."
    else:
        available = parse_integer(available_raw, 0, MAX_COPIES)
        if available is None:
            errors["copies_available"] = f"Available copies must be between 0 and {MAX_COPIES}."
        else:
            cleaned["copies_available"] = available

    if (
        not errors.get("copies_total")
        and not errors.get("copies_available")
        and cleaned.get("copies_available", 0) > cleaned.get("copies_total", 0)
    ):
        errors["copies_available"] = "Available copies cannot exceed total copies."

    if "isbn" in cleaned:
        with get_db().cursor() as cursor:
            if current_id is None:
                cursor.execute("SELECT id FROM books WHERE isbn = %s LIMIT 1", (cleaned["isbn"],))
            else:
                cursor.execute(
                    "SELECT id FROM books WHERE isbn = %s AND id <> %s LIMIT 1",
                    (cleaned["isbn"], current_id),
                )
            if cursor.fetchone():
                errors["isbn"] = "That ISBN is already in the catalog."

    return cleaned, errors


def validation_response(errors: dict[str, str], status: int = 422):
    return jsonify({"error": "Please correct the highlighted fields.", "fields": errors}), status


@app.get("/")
def api_root():
    return jsonify(
        {
            "name": "Shelfwise API",
            "version": "1.0.0",
            "description": "REST API for the online book management application.",
            "endpoints": {
                "health": "GET /api/health",
                "stats": "GET /api/stats",
                "list_books": "GET /api/books",
                "get_book": "GET /api/books/<id>",
                "create_book": "POST /api/books",
                "update_book": "PUT /api/books/<id>",
                "delete_book": "DELETE /api/books/<id>",
            },
        }
    )


@app.get("/api/health")
def health():
    try:
        with get_db().cursor() as cursor:
            cursor.execute("SELECT 1 AS ok")
            cursor.fetchone()
    except pymysql.MySQLError:
        return jsonify({"status": "error", "database": "unavailable", "api": "up"}), 503

    return jsonify({"status": "ok", "database": "connected", "api": "up"})


@app.get("/api/stats")
def stats():
    with get_db().cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) AS total_books, "
            "COALESCE(SUM(copies_total), 0) AS total_copies, "
            "COALESCE(SUM(copies_available), 0) AS available_copies, "
            "COUNT(DISTINCT category) AS category_count "
            "FROM books"
        )
        numbers = cursor.fetchone()
        cursor.execute("SELECT DISTINCT category FROM books ORDER BY category")
        categories = [row["category"] for row in cursor.fetchall()]

    return jsonify(
        {
            "total_books": int(numbers["total_books"]),
            "total_copies": int(numbers["total_copies"]),
            "available_copies": int(numbers["available_copies"]),
            "on_loan": int(numbers["total_copies"]) - int(numbers["available_copies"]),
            "category_count": int(numbers["category_count"]),
            "categories": categories,
        }
    )


@app.get("/api/books")
def list_books():
    q = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "").strip()
    sort_key = (request.args.get("sort") or "title").strip().lower()
    order_by = SORT_OPTIONS.get(sort_key, SORT_OPTIONS["title"])

    conditions: list[str] = []
    parameters: list[Any] = []

    if q:
        like = f"%{q}%"
        conditions.append("(title LIKE %s OR author LIKE %s OR isbn LIKE %s OR category LIKE %s)")
        parameters.extend([like, like, like, like])

    if category and category.lower() != "all":
        conditions.append("category = %s")
        parameters.append(category)

    query = f"SELECT {BOOK_COLUMNS} FROM books"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += f" ORDER BY {order_by}"

    with get_db().cursor() as cursor:
        cursor.execute(query, tuple(parameters))
        rows = cursor.fetchall()

    return jsonify(
        {
            "books": [serialize_book(row) for row in rows],
            "count": len(rows),
            "filters": {"q": q, "category": category or "all", "sort": sort_key if sort_key in SORT_OPTIONS else "title"},
        }
    )


@app.get("/api/books/<int:book_id>")
def get_book(book_id: int):
    book = fetch_book(book_id)
    if not book:
        return jsonify({"error": "Book not found."}), 404
    return jsonify({"book": book})


@app.post("/api/books")
def create_book():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    cleaned, errors = validate_book(payload)
    if errors:
        return validation_response(errors)

    try:
        with get_db().cursor() as cursor:
            cursor.execute(
                "INSERT INTO books (title, author, isbn, category, publication_year, copies_total, copies_available) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    cleaned["title"],
                    cleaned["author"],
                    cleaned["isbn"],
                    cleaned["category"],
                    cleaned["publication_year"],
                    cleaned["copies_total"],
                    cleaned["copies_available"],
                ),
            )
            new_id = cursor.lastrowid
    except pymysql.err.IntegrityError:
        return validation_response({"isbn": "That ISBN is already in the catalog."}, 409)

    return jsonify({"message": "Book added to the catalog.", "book": fetch_book(int(new_id))}), 201


@app.put("/api/books/<int:book_id>")
def update_book(book_id: int):
    existing = fetch_book(book_id)
    if not existing:
        return jsonify({"error": "Book not found."}), 404

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    cleaned, errors = validate_book(payload, current_id=book_id)
    if errors:
        return validation_response(errors)

    try:
        with get_db().cursor() as cursor:
            cursor.execute(
                "UPDATE books SET title=%s, author=%s, isbn=%s, category=%s, publication_year=%s, "
                "copies_total=%s, copies_available=%s WHERE id=%s",
                (
                    cleaned["title"],
                    cleaned["author"],
                    cleaned["isbn"],
                    cleaned["category"],
                    cleaned["publication_year"],
                    cleaned["copies_total"],
                    cleaned["copies_available"],
                    book_id,
                ),
            )
    except pymysql.err.IntegrityError:
        return validation_response({"isbn": "That ISBN is already in the catalog."}, 409)

    return jsonify({"message": "Book updated.", "book": fetch_book(book_id)})


@app.delete("/api/books/<int:book_id>")
def delete_book(book_id: int):
    existing = fetch_book(book_id)
    if not existing:
        return jsonify({"error": "Book not found."}), 404

    with get_db().cursor() as cursor:
        cursor.execute("DELETE FROM books WHERE id = %s", (book_id,))

    return jsonify({"message": "Book removed from the catalog.", "id": book_id})


@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "Endpoint not found."}), 404


@app.errorhandler(405)
def method_not_allowed(_error):
    return jsonify({"error": "Method not allowed for this endpoint."}), 405


@app.errorhandler(pymysql.MySQLError)
def database_error(error):
    app.logger.exception("Database error: %s", error)
    return jsonify({"error": "The database is unavailable. Please try again shortly."}), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
