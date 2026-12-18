"""Daymark REST API. libpq reads PGHOST and the other PG* variables from Compose."""

from datetime import date

import psycopg
from flask import Flask, abort, jsonify, request
from psycopg.rows import dict_row
from werkzeug.exceptions import HTTPException

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
FIELDS = {"title", "details", "status", "priority", "due_date"}


def database():
    return psycopg.connect(row_factory=dict_row, connect_timeout=3)


def serialize(row):
    # Send date-only values without a time zone, exactly as entered in the browser.
    return {**row, "due_date": row["due_date"].isoformat() if row["due_date"] else None}


def read_fields():
    data = request.get_json()
    if not isinstance(data, dict) or not data or data.keys() - FIELDS:
        abort(400, "Supply a JSON object with valid task fields.")
    if request.method != "PATCH" and "title" not in data:
        abort(400, "A task title is required.")

    for field, length in (("title", 100), ("details", 500)):
        if field in data:
            value = data[field]
            if not isinstance(value, str) or "\x00" in value or len(value) > length:
                abort(400, f"Use up to {length} characters for {field}.")
            data[field] = value.strip()
    if data.get("title") == "":
        abort(400, "Enter a task title.")
    if data.get("status", "todo") not in ("todo", "doing", "done"):
        abort(400, "Choose a valid status.")
    if data.get("priority", "medium") not in ("high", "medium", "low"):
        abort(400, "Choose a valid priority.")
    if data.get("due_date") is not None:
        try:
            parsed = date.fromisoformat(data["due_date"])
            if parsed.isoformat() != data["due_date"]:
                raise ValueError
            data["due_date"] = parsed
        except (TypeError, ValueError):
            abort(400, "Enter a valid date in YYYY-MM-DD format.")
    return data


def defaults():
    return {"details": "", "status": "todo", "priority": "medium", "due_date": None}


@app.errorhandler(HTTPException)
def http_error(error):
    return jsonify(error=error.description), error.code


@app.errorhandler(psycopg.Error)
def database_error(error):
    app.logger.error("Database error: %s", type(error).__name__)
    return jsonify(error="Database unavailable. Please try again."), 503


@app.get("/api/health")
def health():
    with database() as db:
        db.execute("SELECT 1 FROM tasks LIMIT 1")
    return jsonify(status="ok", database="connected")


@app.get("/api/tasks")
def list_tasks():
    with database() as db:
        rows = db.execute("SELECT * FROM tasks ORDER BY due_date NULLS LAST, id").fetchall()
    return jsonify([serialize(row) for row in rows])


@app.post("/api/tasks")
def create_task():
    data = defaults() | read_fields()
    with database() as db:
        row = db.execute(
            """INSERT INTO tasks (title, details, status, priority, due_date)
               VALUES (%(title)s, %(details)s, %(status)s, %(priority)s, %(due_date)s)
               RETURNING *""",
            data,
        ).fetchone()
    return jsonify(serialize(row)), 201, {"Location": f"/api/tasks/{row['id']}"}


@app.route("/api/tasks/<int:task_id>", methods=["GET", "PUT", "PATCH", "DELETE"])
def task(task_id):
    data = read_fields() if request.method in ("PATCH", "PUT") else None
    with database() as db:
        row = db.execute("SELECT * FROM tasks WHERE id = %s FOR UPDATE", (task_id,)).fetchone()
        if not row:
            abort(404, "Task not found. Reload the board.")
        if request.method == "DELETE":
            db.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            return "", 204
        if data is not None:
            values = row if request.method == "PATCH" else defaults()
            row = db.execute(
                """UPDATE tasks SET title = %(title)s, details = %(details)s,
                       status = %(status)s, priority = %(priority)s, due_date = %(due_date)s
                   WHERE id = %(id)s RETURNING *""",
                values | data | {"id": task_id},
            ).fetchone()
    return jsonify(serialize(row))
