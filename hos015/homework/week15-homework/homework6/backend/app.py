import os
import time

import mysql.connector
from flask import Flask, jsonify, request
from mysql.connector import Error

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "user": os.getenv("DB_USER", "task_user"),
    "password": os.getenv("DB_PASSWORD", "task_pass_123"),
    "database": os.getenv("DB_NAME", "task_db"),
    "port": int(os.getenv("DB_PORT", "3306")),
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def initialize_database():
    last_error = None
    for attempt in range(20):
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(200) NOT NULL,
                    description TEXT,
                    status VARCHAR(30) NOT NULL DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            connection.commit()
            cursor.close()
            connection.close()
            print("Database connected and tasks table is ready.")
            return
        except Error as error:
            last_error = error
            print(f"Waiting for MySQL ({attempt + 1}/20): {error}")
            time.sleep(3)
    raise RuntimeError(f"Could not initialize database: {last_error}")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/tasks")
def get_tasks():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, title, description, status FROM tasks ORDER BY id DESC"
    )
    tasks = cursor.fetchall()
    cursor.close()
    connection.close()
    return jsonify(tasks)


@app.post("/api/tasks")
def add_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    status = data.get("status", "Pending")

    if not title:
        return jsonify({"error": "Task title is required."}), 400
    if status not in ["Pending", "In Progress", "Completed"]:
        return jsonify({"error": "Invalid task status."}), 400

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description, status) VALUES (%s, %s, %s)",
        (title, description, status)
    )
    connection.commit()
    task_id = cursor.lastrowid
    cursor.close()
    connection.close()

    return jsonify({
        "id": task_id,
        "title": title,
        "description": description,
        "status": status
    }), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    description = str(data.get("description", "")).strip()
    status = data.get("status", "Pending")

    if not title:
        return jsonify({"error": "Task title is required."}), 400
    if status not in ["Pending", "In Progress", "Completed"]:
        return jsonify({"error": "Invalid task status."}), 400

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE tasks SET title=%s, description=%s, status=%s WHERE id=%s",
        (title, description, status, task_id)
    )
    changed = cursor.rowcount
    connection.commit()
    cursor.close()
    connection.close()

    if changed == 0:
        return jsonify({"error": "Task not found or unchanged."}), 404

    return jsonify({
        "id": task_id,
        "title": title,
        "description": description,
        "status": status
    })


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    deleted = cursor.rowcount
    connection.commit()
    cursor.close()
    connection.close()

    if deleted == 0:
        return jsonify({"error": "Task not found."}), 404
    return jsonify({"message": "Task deleted successfully."})


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
