"""
Homework 6 - Task Management System: REST API (Flask + MySQL)
Student: NEHAL_20243120040

GET    /api/health          -> API and database status
GET    /api/tasks           -> list tasks
POST   /api/tasks           -> create a task   {title, description?, priority?}
PUT    /api/tasks/<id>      -> update a task   {title?, description?, priority?, status?}
DELETE /api/tasks/<id>      -> delete a task
"""
import logging
import os
import time

import pymysql
from flask import Flask, jsonify, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("task-api")

DB = dict(
    host=os.environ.get("DB_HOST", "database"),
    port=int(os.environ.get("DB_PORT", "3306")),
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    database=os.environ["DB_NAME"],
    cursorclass=pymysql.cursors.DictCursor,
    autocommit=True,
)
PRIORITIES = {"low", "medium", "high"}
STATUSES = {"todo", "in_progress", "done"}

app = Flask(__name__)


def get_conn():
    return pymysql.connect(**DB)


def wait_for_db(retries: int = 30):
    for i in range(retries):
        try:
            get_conn().close()
            log.info("Connected to MySQL at %s:%s", DB["host"], DB["port"])
            return
        except pymysql.MySQLError as e:
            log.info("Waiting for database (%s/%s): %s", i + 1, retries, e)
            time.sleep(2)
    raise RuntimeError("Database not reachable")


def row_to_json(r):
    r = dict(r)
    for k in ("created_at", "updated_at"):
        if r.get(k):
            r[k] = r[k].isoformat(sep=" ")
    return r


@app.get("/api/health")
def health():
    try:
        with get_conn() as c, c.cursor() as cur:
            cur.execute("SELECT VERSION() AS version, @@hostname AS host, COUNT(*) AS tasks FROM tasks")
            info = cur.fetchone()
        return jsonify({"api": "ok", "database": "connected", "mysql_version": info["version"],
                        "db_container": info["host"], "tasks": info["tasks"],
                        "api_container": os.environ.get("HOSTNAME", "")})
    except pymysql.MySQLError as e:
        return jsonify({"api": "ok", "database": "error", "detail": str(e)}), 503


@app.get("/api/tasks")
def list_tasks():
    with get_conn() as c, c.cursor() as cur:
        cur.execute("SELECT * FROM tasks ORDER BY FIELD(status,'todo','in_progress','done'), id")
        return jsonify([row_to_json(r) for r in cur.fetchall()])


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    priority = data.get("priority", "medium")
    if not title:
        return jsonify({"error": "title is required"}), 400
    if priority not in PRIORITIES:
        return jsonify({"error": "priority must be low, medium or high"}), 400
    with get_conn() as c, c.cursor() as cur:
        cur.execute("INSERT INTO tasks (title, description, priority) VALUES (%s, %s, %s)",
                    (title, (data.get("description") or "").strip(), priority))
        new_id = cur.lastrowid
        cur.execute("SELECT * FROM tasks WHERE id=%s", (new_id,))
        task = row_to_json(cur.fetchone())
    log.info("Created task %s: %s", new_id, title)
    return jsonify(task), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    fields, values = [], []
    if "title" in data:
        if not str(data["title"]).strip():
            return jsonify({"error": "title cannot be empty"}), 400
        fields.append("title=%s"); values.append(str(data["title"]).strip())
    if "description" in data:
        fields.append("description=%s"); values.append(str(data["description"]).strip())
    if "priority" in data:
        if data["priority"] not in PRIORITIES:
            return jsonify({"error": "priority must be low, medium or high"}), 400
        fields.append("priority=%s"); values.append(data["priority"])
    if "status" in data:
        if data["status"] not in STATUSES:
            return jsonify({"error": "status must be todo, in_progress or done"}), 400
        fields.append("status=%s"); values.append(data["status"])
    if not fields:
        return jsonify({"error": "nothing to update"}), 400
    with get_conn() as c, c.cursor() as cur:
        cur.execute(f"UPDATE tasks SET {', '.join(fields)} WHERE id=%s", (*values, task_id))
        cur.execute("SELECT * FROM tasks WHERE id=%s", (task_id,))
        task = cur.fetchone()
    if not task:
        return jsonify({"error": "task not found"}), 404
    log.info("Updated task %s: %s", task_id, data)
    return jsonify(row_to_json(task))


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with get_conn() as c, c.cursor() as cur:
        deleted = cur.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    if not deleted:
        return jsonify({"error": "task not found"}), 404
    log.info("Deleted task %s", task_id)
    return jsonify({"deleted": task_id})


wait_for_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("API_PORT", "5000")))
