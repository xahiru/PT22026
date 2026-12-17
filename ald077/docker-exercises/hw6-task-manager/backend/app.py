import os

import pymysql
from flask import Flask, jsonify, request

app = Flask(__name__)


def query(sql, args=()):
    """Run one statement and return (rows, last_id, affected_rows)."""
    conn = pymysql.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )
    try:
        with conn.cursor() as cur:
            affected = cur.execute(sql, args)
            return cur.fetchall(), cur.lastrowid, affected
    finally:
        conn.close()


@app.get("/api/health")
def health():
    query("SELECT 1")
    return jsonify(status="ok", database="connected")


@app.get("/api/tasks")
def list_tasks():
    rows, _, _ = query("SELECT id, title, done FROM tasks ORDER BY id DESC")
    return jsonify([{**r, "done": bool(r["done"])} for r in rows])


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title or len(title) > 200:
        return jsonify(error="title must be 1-200 characters"), 400
    _, task_id, _ = query("INSERT INTO tasks (title) VALUES (%s)", (title,))
    return jsonify(id=task_id, title=title, done=False), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    if not isinstance(data.get("done"), bool):
        return jsonify(error="done must be true or false"), 400
    query("UPDATE tasks SET done = %s WHERE id = %s", (data["done"], task_id))
    return jsonify(id=task_id, done=data["done"])


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    _, _, affected = query("DELETE FROM tasks WHERE id = %s", (task_id,))
    if not affected:
        return jsonify(error="not found"), 404
    return "", 204
