
from flask import Flask, request, jsonify
import mysql.connector
import os
import time

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "taskuser"),
        password=os.getenv("DB_PASSWORD", "taskpass"),
        database=os.getenv("DB_NAME", "taskdb")
    )

def initialize_database():
    for attempt in range(30):
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    description TEXT,
                    status VARCHAR(30) DEFAULT 'Pending'
                )
            """)
            conn.commit()
            cursor.close()
            conn.close()
            print("Database initialized successfully!")
            return
        except mysql.connector.Error as error:
            print("Database not ready:", error)
            time.sleep(2)

    raise RuntimeError("Could not connect to MySQL database")

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
    tasks = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(tasks)

@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json()
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()

    if not title:
        return jsonify({"error": "Task title is required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description) VALUES (%s, %s)",
        (title, description)
    )
    conn.commit()
    task_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({"message": "Task added", "id": task_id}), 201

@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json()
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()
    status = data.get("status", "Pending")

    if not title:
        return jsonify({"error": "Task title is required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE tasks
           SET title=%s, description=%s, status=%s
           WHERE id=%s""",
        (title, description, status, task_id)
    )
    conn.commit()
    updated = cursor.rowcount
    cursor.close()
    conn.close()

    if updated == 0:
        return jsonify({"error": "Task not found"}), 404

    return jsonify({"message": "Task updated"})

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    conn.commit()
    deleted = cursor.rowcount
    cursor.close()
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Task not found"}), 404

    return jsonify({"message": "Task deleted"})

if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
