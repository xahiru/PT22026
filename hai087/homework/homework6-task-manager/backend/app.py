"""REST API for the Task Management System (Flask + MySQL)."""
import os
import time

import pymysql
from flask import Flask, jsonify, request

app = Flask(__name__)
app.logger.setLevel("INFO")

# All configuration comes from environment variables (set in docker-compose.yml)
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_NAME = os.environ.get("DB_NAME", "tasks_db")
DB_USER = os.environ.get("DB_USER", "task_user")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "task_pass")
APP_NAME = os.environ.get("APP_NAME", "Task Management System")

VALID_STATUSES = ("todo", "in_progress", "done")


def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        connect_timeout=5,
    )


def init_db():
    """Create the tasks table. Retries while MySQL is still starting."""
    for attempt in range(1, 31):
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(
                    """CREATE TABLE IF NOT EXISTS tasks (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        title VARCHAR(150) NOT NULL,
                        description TEXT,
                        status VARCHAR(20) NOT NULL DEFAULT 'todo',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )"""
                )
            conn.close()
            app.logger.info("Database ready (%s:%s/%s)", DB_HOST, DB_PORT, DB_NAME)
            return
        except pymysql.MySQLError as exc:
            app.logger.warning("Database not ready (attempt %s/30): %s", attempt, exc)
            time.sleep(2)
    raise RuntimeError("Could not connect to the database")


def clean_task(data):
    """Validate the JSON body. Returns (task, error)."""
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "") or "").strip()
    status = str(data.get("status", "todo")).strip()
    if not title:
        return None, "Title is required"
    if len(title) > 150:
        return None, "Title must be 150 characters or fewer"
    if status not in VALID_STATUSES:
        return None, "Status must be one of: " + ", ".join(VALID_STATUSES)
    return {"title": title, "description": description, "status": status}, None


def serialize(row):
    row["created_at"] = row["created_at"].strftime("%Y-%m-%d %H:%M:%S")
    return row


@app.route("/api/health")
def health():
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
        conn.close()
        database = "connected"
    except pymysql.MySQLError:
        database = "unreachable"
    code = 200 if database == "connected" else 503
    return jsonify(status="ok", app=APP_NAME, database=database), code


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM tasks ORDER BY id DESC")
        rows = [serialize(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)


@app.route("/api/tasks", methods=["POST"])
def create_task():
    task, error = clean_task(request.get_json(silent=True) or {})
    if error:
        return jsonify(error=error), 400
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tasks (title, description, status) VALUES (%s, %s, %s)",
            (task["title"], task["description"], task["status"]),
        )
        new_id = cur.lastrowid
        cur.execute("SELECT * FROM tasks WHERE id = %s", (new_id,))
        row = serialize(cur.fetchone())
    conn.close()
    app.logger.info("Created task %s: %s", new_id, task["title"])
    return jsonify(row), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    task, error = clean_task(request.get_json(silent=True) or {})
    if error:
        return jsonify(error=error), 400
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM tasks WHERE id = %s", (task_id,))
        if not cur.fetchone():
            conn.close()
            return jsonify(error="Task not found"), 404
        cur.execute(
            "UPDATE tasks SET title = %s, description = %s, status = %s WHERE id = %s",
            (task["title"], task["description"], task["status"], task_id),
        )
        cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
        row = serialize(cur.fetchone())
    conn.close()
    app.logger.info("Updated task %s", task_id)
    return jsonify(row)


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        deleted = cur.rowcount
    conn.close()
    if not deleted:
        return jsonify(error="Task not found"), 404
    app.logger.info("Deleted task %s", task_id)
    return jsonify(deleted=task_id)


init_db()
