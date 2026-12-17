"""REST API for the multi-container Task Management System."""

from __future__ import annotations

import os
import time
from datetime import date, datetime

import pymysql
from flask import Flask, jsonify, request
from pymysql.cursors import DictCursor

app = Flask(__name__)
app.json.sort_keys = False

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "taskuser"),
    "password": os.getenv("DB_PASSWORD", "taskpass"),
    "database": os.getenv("DB_NAME", "taskdb"),
    "charset": "utf8mb4",
}

PRIORITIES = {"low", "medium", "high"}
STATUSES = {"todo", "in_progress", "done"}


def get_connection() -> pymysql.connections.Connection:
    return pymysql.connect(
        **DB_CONFIG,
        cursorclass=DictCursor,
        autocommit=True,
    )


def init_db() -> None:
    """Make sure the tasks table exists. Compose waits for MySQL to be healthy first."""
    last_error = None
    for _ in range(20):
        try:
            connection = get_connection()
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        CREATE TABLE IF NOT EXISTS tasks (
                            id INT UNSIGNED NOT NULL AUTO_INCREMENT,
                            title VARCHAR(160) NOT NULL,
                            description TEXT NULL,
                            priority ENUM('low', 'medium', 'high') NOT NULL DEFAULT 'medium',
                            status ENUM('todo', 'in_progress', 'done') NOT NULL DEFAULT 'todo',
                            due_date DATE NULL,
                            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                            updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                            PRIMARY KEY (id)
                        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                        """
                    )
                return
            finally:
                connection.close()
        except pymysql.MySQLError as exc:
            last_error = exc
            time.sleep(2)

    raise RuntimeError("Could not initialise the database") from last_error


def serialize_task(row: dict) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"] or "",
        "priority": row["priority"],
        "status": row["status"],
        "due_date": row["due_date"].isoformat() if row["due_date"] else None,
        "created_at": row["created_at"].isoformat(timespec="seconds") if row["created_at"] else None,
        "updated_at": row["updated_at"].isoformat(timespec="seconds") if row["updated_at"] else None,
    }


def normalize_date(raw) -> tuple[date | None, str | None]:
    if raw is None or raw == "":
        return None, None
    if isinstance(raw, date):
        return raw, None
    try:
        return datetime.strptime(str(raw).strip(), "%Y-%m-%d").date(), None
    except ValueError:
        return None, "due_date must use the YYYY-MM-DD format."


def build_task(data: dict, existing: dict | None = None) -> tuple[dict | None, list[str]]:
    base = existing or {
        "title": "",
        "description": "",
        "priority": "medium",
        "status": "todo",
        "due_date": None,
    }

    title = str(data.get("title", base["title"]) or "").strip()
    description = str(data.get("description", base["description"]) or "").strip()
    priority = str(data.get("priority", base["priority"]) or "medium").lower()
    status = str(data.get("status", base["status"]) or "todo").lower()

    raw_due = data.get("due_date", base["due_date"])
    due_date, date_error = normalize_date(raw_due)

    errors: list[str] = []

    if not title:
        errors.append("Title is required.")
    elif len(title) > 160:
        errors.append("Title must be 160 characters or fewer.")

    if priority not in PRIORITIES:
        errors.append("Priority must be low, medium or high.")

    if status not in STATUSES:
        errors.append("Status must be todo, in_progress or done.")

    if date_error:
        errors.append(date_error)

    if errors:
        return None, errors

    return {
        "title": title,
        "description": description,
        "priority": priority,
        "status": status,
        "due_date": due_date,
    }, []


@app.errorhandler(pymysql.MySQLError)
def handle_database_error(_error):
    return jsonify({"error": "The database is currently unavailable."}), 503


@app.get("/health")
def health():
    try:
        connection = get_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        finally:
            connection.close()
    except pymysql.MySQLError:
        return jsonify({"status": "error", "database": "disconnected"}), 503

    return jsonify({"status": "ok", "database": "connected", "service": "task-api"})


@app.get("/api/tasks")
def list_tasks():
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM tasks
                ORDER BY FIELD(status, 'todo', 'in_progress', 'done'),
                         (due_date IS NULL),
                         due_date ASC,
                         id DESC
                """
            )
            rows = cursor.fetchall()
    finally:
        connection.close()

    return jsonify([serialize_task(row) for row in rows])


@app.get("/api/tasks/<int:task_id>")
def get_task(task_id: int):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
            row = cursor.fetchone()
    finally:
        connection.close()

    if row is None:
        return jsonify({"error": "Task not found."}), 404

    return jsonify(serialize_task(row))


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON body is required."}), 400

    task, errors = build_task(data)
    if errors:
        return jsonify({"error": errors[0], "errors": errors}), 400

    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO tasks (title, description, priority, status, due_date)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    task["title"],
                    task["description"],
                    task["priority"],
                    task["status"],
                    task["due_date"],
                ),
            )
            task_id = cursor.lastrowid
            cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
            row = cursor.fetchone()
    finally:
        connection.close()

    return jsonify(serialize_task(row)), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def update_task(task_id: int):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON body is required."}), 400

    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
            existing = cursor.fetchone()

            if existing is None:
                return jsonify({"error": "Task not found."}), 404

            task, errors = build_task(data, existing)
            if errors:
                return jsonify({"error": errors[0], "errors": errors}), 400

            cursor.execute(
                """
                UPDATE tasks
                SET title = %s,
                    description = %s,
                    priority = %s,
                    status = %s,
                    due_date = %s
                WHERE id = %s
                """,
                (
                    task["title"],
                    task["description"],
                    task["priority"],
                    task["status"],
                    task["due_date"],
                    task_id,
                ),
            )
            cursor.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
            row = cursor.fetchone()
    finally:
        connection.close()

    return jsonify(serialize_task(row))


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id: int):
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            deleted = cursor.rowcount
    finally:
        connection.close()

    if deleted == 0:
        return jsonify({"error": "Task not found."}), 404

    return jsonify({"ok": True, "deleted_id": task_id})


init_db()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
