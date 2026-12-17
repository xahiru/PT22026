import os

import psycopg
from flask import Flask, request
from psycopg.rows import dict_row

app = Flask(__name__)


def connect():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        row_factory=dict_row,
    )


@app.get("/api/tasks")
def list_tasks():
    with connect() as db:
        return db.execute(
            "SELECT id, title, done FROM tasks ORDER BY id"
        ).fetchall()


@app.post("/api/tasks")
def add_task():
    payload = request.get_json(silent=True)
    title = payload.get("title") if isinstance(payload, dict) else None

    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 120:
        return {"error": "Enter a title from 1 to 120 characters."}, 400

    with connect() as db:
        task = db.execute(
            "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done",
            (title.strip(),),
        ).fetchone()

    return task, 201


@app.patch("/api/tasks/<int:task_id>")
def toggle_task(task_id):
    with connect() as db:
        task = db.execute(
            "UPDATE tasks SET done = NOT done WHERE id = %s RETURNING id, title, done",
            (task_id,),
        ).fetchone()

    if task is None:
        return {"error": "Task not found."}, 404

    return task


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with connect() as db:
        result = db.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        if result.rowcount == 0:
            return {"error": "Task not found."}, 404

    return "", 204