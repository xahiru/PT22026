import os
import time
import pymysql
from flask import Flask, request, jsonify

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "bookuser"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "book_db"),
    "cursorclass": pymysql.cursors.DictCursor,
}


def db():
    """Open a database connection (retry a few times while MySQL starts)."""
    for _ in range(10):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.err.OperationalError:
            time.sleep(2)
    raise


@app.route("/api/health")
def health():
    conn = db()
    with conn.cursor() as cur:
        cur.execute("SELECT 1 AS ok")
        cur.fetchone()
    conn.close()
    return jsonify({"status": "ok", "database": "connected"})


@app.route("/api/books", methods=["GET"])
def list_books():
    conn = db()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM books ORDER BY id DESC")
        books = cur.fetchall()
    conn.close()
    return jsonify(books)


@app.route("/api/books", methods=["POST"])
def add_book():
    data = request.get_json()
    conn = db()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO books (title, author, category, year) VALUES (%s, %s, %s, %s)",
            (data["title"], data["author"], data["category"], data["year"]),
        )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({"id": new_id, "message": "Book added"}), 201


@app.route("/api/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.get_json()
    conn = db()
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE books SET title=%s, author=%s, category=%s, year=%s WHERE id=%s",
            (data["title"], data["author"], data["category"], data["year"], book_id),
        )
    conn.commit()
    conn.close()
    return jsonify({"message": "Book updated"})


@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    conn = db()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM books WHERE id=%s", (book_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Book deleted"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)