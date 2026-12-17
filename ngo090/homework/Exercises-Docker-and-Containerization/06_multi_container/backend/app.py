import os

import mysql.connector
from flask import Flask, jsonify, request
from flask_cors import CORS


app = Flask(__name__)
CORS(app)


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "task_user"),
        password=os.getenv("DB_PASSWORD", "task_password"),
        database=os.getenv("DB_NAME", "tasks_db"),
    )


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/tasks")
def get_tasks():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT id, title, description, status "
        "FROM tasks ORDER BY id DESC"
    )
    tasks = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(tasks)


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    description = data.get("description", "").strip()

    if not title:
        return jsonify({"error": "Title is required"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO tasks (title, description) VALUES (%s, %s)",
        (title, description),
    )
    connection.commit()

    task_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return jsonify({
        "id": task_id,
        "title": title,
        "description": description,
        "status": "pending",
    }), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    description = data.get("description", "").strip()
    status = data.get("status", "pending")

    if not title:
        return jsonify({"error": "Title is required"}), 400

    if status not in ["pending", "completed"]:
        return jsonify({"error": "Invalid status"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE tasks SET title = %s, description = %s, status = %s "
        "WHERE id = %s",
        (title, description, status, task_id),
    )
    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({"message": "Task updated successfully"})


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({"message": "Task deleted successfully"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)