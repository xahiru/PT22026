"""MySQL access for the Task Management API (PyMySQL, no ORM)."""
import logging
import os
import time
from contextlib import contextmanager

import pymysql
import pymysql.cursors

log = logging.getLogger("tasks.db")

# All connection settings come from environment variables (see docker-compose.yml).
DB_HOST = os.getenv("DB_HOST", "db")  # "db" = the Compose service name (Docker DNS)
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "taskdb")
DB_USER = os.getenv("DB_USER", "taskuser")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
    id          INT UNSIGNED  NOT NULL AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(120)  NOT NULL,
    description VARCHAR(1000) NOT NULL DEFAULT '',
    priority    ENUM('low','medium','high') NOT NULL DEFAULT 'medium',
    due_date    DATE          NULL,
    completed   TINYINT(1)    NOT NULL DEFAULT 0,
    created_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_tasks_completed (completed),
    INDEX idx_tasks_due (due_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
"""


def connect():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
        connect_timeout=5,
    )


@contextmanager
def get_conn():
    """One short-lived connection per request; commit on success, rollback on error."""
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def wait_for_db(attempts: int = 30, delay: float = 2.0) -> bool:
    """Wait until MySQL accepts connections, then make sure the table exists."""
    for n in range(1, attempts + 1):
        try:
            with get_conn() as conn, conn.cursor() as cur:
                cur.execute(SCHEMA_SQL)
            log.info("Database ready at %s:%s/%s (attempt %d)", DB_HOST, DB_PORT, DB_NAME, n)
            return True
        except pymysql.MySQLError as exc:
            log.warning("Database not ready (attempt %d/%d): %s", n, attempts, exc)
            time.sleep(delay)
    log.error("Database still unreachable after %d attempts; API will answer 503", attempts)
    return False


def ping() -> bool:
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1 AS ok")
            return cur.fetchone()["ok"] == 1
    except pymysql.MySQLError:
        return False
