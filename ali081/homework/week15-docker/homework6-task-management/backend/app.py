import os
from datetime import date

import pymysql
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
        autocommit=True
    )


def validate_task(data):
    if not isinstance(data, dict):
        raise ValueError("Invalid request.")

    title = data.get("title", "")
    description = data.get("description", "")
    priority = data.get("priority", "Medium")
    status = data.get("status", "Pending")
    due_date = data.get("due_date") or None

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title is required.")

    if len(title) > 150:
        raise ValueError("Title is too long.")

    if not isinstance(description, str) or len(description) > 5000:
        raise ValueError("Invalid description.")

    if priority not in ["Low", "Medium", "High"]:
        raise ValueError("Invalid priority.")

    if status not in ["Pending", "In Progress", "Completed"]:
        raise ValueError("Invalid status.")

    if due_date:
        try:
            due_date = date.fromisoformat(due_date).isoformat()
        except (ValueError, TypeError):
            raise ValueError("Invalid due date.")

    return (
        title.strip(),
        description.strip(),
        priority,
        status,
        due_date
    )


@app.errorhandler(ValueError)
def validation_error(error):
    return jsonify({"error": str(error)}), 400


@app.errorhandler(pymysql.MySQLError)
def database_error(error):
    app.logger.error("Database operation failed.")
    return jsonify({"error": "Database unavailable."}), 503


@app.get("/api/health")
def health():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

    return jsonify({
        "status": "healthy",
        "backend": "connected",
        "database": "connected"
    })


@app.get("/api/tasks")
def get_tasks():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, title, description,
                       priority, status,
                       DATE_FORMAT(due_date, '%Y-%m-%d')
                           AS due_date,
                       DATE_FORMAT(created_at,
                           '%Y-%m-%d %H:%i:%s')
                           AS created_at
                FROM tasks
                ORDER BY id DESC
            """)

            tasks = cursor.fetchall()

    return jsonify(tasks)


@app.post("/api/tasks")
def create_task():
    values = validate_task(request.get_json(silent=True))

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO tasks
                (title, description, priority, status, due_date)
                VALUES (%s, %s, %s, %s, %s)
            """, values)

            task_id = cursor.lastrowid

    return jsonify({
        "message": "Task created successfully.",
        "id": task_id
    }), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    values = validate_task(request.get_json(silent=True))

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT id FROM tasks WHERE id = %s",
                (task_id,)
            )

            if not cursor.fetchone():
                return jsonify({"error": "Task not found."}), 404

            cursor.execute("""
                UPDATE tasks
                SET title = %s,
                    description = %s,
                    priority = %s,
                    status = %s,
                    due_date = %s
                WHERE id = %s
            """, (*values, task_id))

    return jsonify({
        "message": "Task updated successfully."
    })


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM tasks WHERE id = %s",
                (task_id,)
            )

            if cursor.rowcount == 0:
                return jsonify({"error": "Task not found."}), 404

    return jsonify({
        "message": "Task deleted successfully."
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
