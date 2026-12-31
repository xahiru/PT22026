"""Task Management System: REST API.

GET    /api/health       check the database connection
GET    /api/tasks        list all tasks
POST   /api/tasks        add a task
PUT    /api/tasks/<id>   change a task
DELETE /api/tasks/<id>   delete a task
"""
import os
from datetime import date

import pymysql
from flask import Flask, jsonify, request

app = Flask(__name__)
PRIORITIES = ("low", "medium", "high")
STATUSES = ("todo", "doing", "done")


def run_sql(sql, values=()):
    """Run one SQL statement. Returns (rows, number of matched rows, new id)."""
    connection = pymysql.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        # Count matched rows, even if an update changes nothing
        client_flag=pymysql.constants.CLIENT.FOUND_ROWS,
    )
    try:
        with connection.cursor() as cursor:
            count = cursor.execute(sql, values)
            return cursor.fetchall(), count, cursor.lastrowid
    finally:
        connection.close()


def find_task(task_id):
    rows, _, _ = run_sql("SELECT id, title, priority, status, due_date FROM tasks WHERE id = %s", (task_id,))
    return to_json(rows[0]) if rows else None


def to_json(task):
    task["due_date"] = task["due_date"].isoformat() if task["due_date"] else None
    return task


def read_task(data):
    """Check the values sent by the user. Returns (task, error message)."""
    if not isinstance(data, dict):
        return None, "Send the task as JSON."
    title = str(data.get("title") or "").strip()
    if not title or len(title) > 150:
        return None, "The title must have 1 to 150 characters."
    priority = data.get("priority", "medium")
    status = data.get("status", "todo")
    if priority not in PRIORITIES:
        return None, "The priority must be low, medium or high."
    if status not in STATUSES:
        return None, "The status must be todo, doing or done."
    due_date = data.get("due_date") or None
    if due_date:
        try:
            due_date = date.fromisoformat(due_date)
        except (TypeError, ValueError):
            return None, "The due date must look like 2026-12-31."
    return (title, priority, status, due_date), None


@app.get("/api/health")
def health():
    run_sql("SELECT 1")
    return jsonify(status="ok", database="connected")


@app.get("/api/tasks")
def list_tasks():
    rows, _, _ = run_sql("SELECT id, title, priority, status, due_date FROM tasks ORDER BY id")
    return jsonify([to_json(row) for row in rows])


@app.post("/api/tasks")
def add_task():
    task, error = read_task(request.get_json(silent=True))
    if error:
        return jsonify(error=error), 400
    _, _, new_id = run_sql(
        "INSERT INTO tasks (title, priority, status, due_date) VALUES (%s, %s, %s, %s)", task
    )
    return jsonify(find_task(new_id)), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    task, error = read_task(request.get_json(silent=True))
    if error:
        return jsonify(error=error), 400
    _, count, _ = run_sql(
        "UPDATE tasks SET title = %s, priority = %s, status = %s, due_date = %s WHERE id = %s",
        (*task, task_id),
    )
    if not count:
        return jsonify(error="Task not found."), 404
    return jsonify(find_task(task_id))


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    _, count, _ = run_sql("DELETE FROM tasks WHERE id = %s", (task_id,))
    if not count:
        return jsonify(error="Task not found."), 404
    return "", 204


@app.errorhandler(pymysql.MySQLError)
def database_error(error):
    app.logger.error("Database error: %s", error)
    return jsonify(error="The database is not available."), 503
