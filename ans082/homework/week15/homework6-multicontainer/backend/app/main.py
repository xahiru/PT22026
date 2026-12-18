"""Task Management REST API - Homework 6 (FastAPI + MySQL).

Endpoints
    GET    /health          liveness + database check (503 when the DB is down)
    GET    /stats           counts for the dashboard
    GET    /tasks           list (?status=all|open|done  &q=search text)
    POST   /tasks           create
    GET    /tasks/{id}      read one
    PATCH  /tasks/{id}      update some fields (title, description, priority, due_date, completed)
    DELETE /tasks/{id}      delete
Interactive documentation: /docs
"""
import logging
import os
from contextlib import asynccontextmanager
from typing import Literal, Optional

import pymysql
from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

import database as dbm
from schemas import Stats, Task, TaskCreate, TaskUpdate

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("tasks.api")

COLUMNS = "id, title, description, priority, due_date, completed, created_at, updated_at"

# The browser runs the frontend from http://localhost:8085 and calls this API on
# another port, so the API must allow that origin (CORS). Configurable via env.
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:8085").split(",") if o.strip()]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await run_in_threadpool(dbm.wait_for_db)  # wait for MySQL, create table if needed
    yield


app = FastAPI(
    title="Task Management API",
    version="1.0",
    description="REST API for the Homework 6 multi-container app (frontend + backend + MySQL).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


# --- error handling ---------------------------------------------------------
@app.exception_handler(pymysql.err.OperationalError)
@app.exception_handler(pymysql.err.InterfaceError)
async def db_unavailable(_request: Request, exc: Exception):
    log.error("Database error: %s", exc)
    return JSONResponse(status_code=503, content={"detail": "Database unavailable, try again in a moment."})


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _get_or_404(cur, task_id: int) -> dict:
    cur.execute(f"SELECT {COLUMNS} FROM tasks WHERE id = %s", (task_id,))
    row = cur.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return row


# --- routes -----------------------------------------------------------------
@app.get("/")
def root():
    return {"service": "task-api", "docs": "/docs", "health": "/health", "tasks": "/tasks"}


@app.get("/health")
def health():
    if dbm.ping():
        return {"status": "ok", "database": "up"}
    return JSONResponse(status_code=503, content={"status": "degraded", "database": "down"})


@app.get("/stats", response_model=Stats)
def stats():
    sql = """
        SELECT COUNT(*)                                                                  AS total,
               COALESCE(SUM(completed = 0), 0)                                           AS open_count,
               COALESCE(SUM(completed = 1), 0)                                           AS done_count,
               COALESCE(SUM(completed = 0 AND due_date IS NOT NULL AND due_date < CURDATE()), 0) AS overdue_count
        FROM tasks
    """
    with dbm.get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql)
        r = cur.fetchone()
    return Stats(
        total=int(r["total"]),
        open=int(r["open_count"]),
        done=int(r["done_count"]),
        overdue=int(r["overdue_count"]),
    )


@app.get("/tasks", response_model=list[Task])
def list_tasks(
    status: Literal["all", "open", "done"] = "all",
    q: Optional[str] = Query(default=None, max_length=100),
):
    where, params = [], []
    if status == "open":
        where.append("completed = 0")
    elif status == "done":
        where.append("completed = 1")
    if q and q.strip():
        like = "%" + _escape_like(q.strip()) + "%"
        where.append("(title LIKE %s OR description LIKE %s)")
        params += [like, like]

    sql = f"SELECT {COLUMNS} FROM tasks"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY completed ASC, FIELD(priority, 'high', 'medium', 'low'), due_date IS NULL, due_date ASC, id DESC"

    with dbm.get_conn() as conn, conn.cursor() as cur:
        cur.execute(sql, tuple(params))
        return cur.fetchall()


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(body: TaskCreate):
    with dbm.get_conn() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tasks (title, description, priority, due_date) VALUES (%s, %s, %s, %s)",
            (body.title, body.description, body.priority, body.due_date),
        )
        new_id = cur.lastrowid
        row = _get_or_404(cur, new_id)
    log.info("task created id=%s priority=%s", new_id, body.priority)
    return row


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    with dbm.get_conn() as conn, conn.cursor() as cur:
        return _get_or_404(cur, task_id)


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, body: TaskUpdate):
    fields = body.model_dump(exclude_unset=True)
    for name in ("title", "priority", "completed"):
        if name in fields and fields[name] is None:
            raise HTTPException(status_code=422, detail=f"{name} must not be null")
    if "description" in fields and fields["description"] is None:
        fields["description"] = ""
    if not fields:
        raise HTTPException(status_code=422, detail="Send at least one field to update")

    # Column names come from the fixed model above, never from user text.
    assignments = ", ".join(f"{name} = %s" for name in fields)
    with dbm.get_conn() as conn, conn.cursor() as cur:
        _get_or_404(cur, task_id)  # 404 first if the task does not exist
        cur.execute(f"UPDATE tasks SET {assignments} WHERE id = %s", (*fields.values(), task_id))
        row = _get_or_404(cur, task_id)
    log.info("task updated id=%s fields=%s", task_id, ",".join(fields))
    return row


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    with dbm.get_conn() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    log.info("task deleted id=%s", task_id)
    return Response(status_code=204)
