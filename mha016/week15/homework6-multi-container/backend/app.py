"""REST API for the Student Course Registration System.

The API runs inside the ``backend`` container (Gunicorn) and is only reachable
from the ``frontend`` container through the shared Docker network. Every
database setting is read from environment variables, so no credentials are
hard-coded in this file.
"""

from __future__ import annotations

import os
import re
import time
from datetime import datetime, timezone

import pymysql
from flask import Flask, g, jsonify, request
from pymysql.cursors import DictCursor
from werkzeug.exceptions import HTTPException


# ---------------------------------------------------------------------------
# Configuration (database settings are injected by docker-compose.yml)
# ---------------------------------------------------------------------------

def _env_required(name: str) -> str:
    """Return a required environment variable, or fail with a clear message."""
    value = os.environ.get(name)
    if value is None or value == "":
        raise RuntimeError(
            "Missing required environment variable %s. docker-compose.yml "
            "provides it for the backend service; set it explicitly when "
            "running the API outside Docker." % name
        )
    return value


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, str(default)))
    except (TypeError, ValueError):
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, str(default)))
    except (TypeError, ValueError):
        return default


# All connection settings come from the environment (docker-compose.yml injects
# them for the backend service). No credentials are hard-coded in this file.
DB_CONFIG = {
    "host": _env_required("DB_HOST"),
    "port": _env_int("DB_PORT", 3306),
    "user": _env_required("DB_USER"),
    "password": _env_required("DB_PASSWORD"),
    "database": _env_required("DB_NAME"),
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
    "autocommit": False,
    "connect_timeout": 5,
    "read_timeout": 10,
    "write_timeout": 10,
    # TIMESTAMP columns are returned in UTC, which makes the JSON timestamps
    # unambiguous for the browser (they are serialised with a trailing "Z").
    "init_command": "SET time_zone = '+00:00'",
}

DB_RETRY_ATTEMPTS = max(1, _env_int("DB_RETRY_ATTEMPTS", 30))
DB_RETRY_DELAY = max(0.0, _env_float("DB_RETRY_DELAY", 2.0))

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = Flask(__name__)
app.json.sort_keys = False


# ---------------------------------------------------------------------------
# SQL statements (parameterised at every call site)
# ---------------------------------------------------------------------------

STUDENT_SELECT = """
    SELECT s.id,
           s.full_name,
           s.email,
           s.student_number,
           s.major,
           s.created_at,
           COALESCE(rc.total, 0) AS registration_count
    FROM students s
    LEFT JOIN (
        SELECT student_id, COUNT(*) AS total
        FROM registrations
        GROUP BY student_id
    ) rc ON rc.student_id = s.id
"""

COURSE_SELECT = """
    SELECT c.id,
           c.course_code,
           c.title,
           c.credits,
           c.capacity,
           c.instructor,
           c.created_at,
           COALESCE(rc.total, 0) AS registered_count
    FROM courses c
    LEFT JOIN (
        SELECT course_id, COUNT(*) AS total
        FROM registrations
        GROUP BY course_id
    ) rc ON rc.course_id = c.id
"""

REGISTRATION_SELECT = """
    SELECT r.id,
           r.student_id,
           r.course_id,
           r.registered_at,
           s.full_name AS student_name,
           s.email AS student_email,
           s.student_number,
           c.course_code,
           c.title AS course_title,
           c.credits,
           c.capacity,
           c.instructor
    FROM registrations r
    JOIN students s ON s.id = r.student_id
    JOIN courses c ON c.id = r.course_id
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def connect_db():
    """Open a new PyMySQL connection using the environment configuration."""
    return pymysql.connect(**DB_CONFIG)


def get_db():
    """Return the connection bound to the current request, opening it on demand."""
    if "db" not in g:
        g.db = connect_db()
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """Always release the request's database connection."""
    connection = g.pop("db", None)
    if connection is not None:
        try:
            connection.close()
        except Exception:  # pragma: no cover - closing must never break a response
            pass


def api_error(message: str, status_code: int):
    """Return a consistent JSON error payload."""
    return jsonify({"error": message}), status_code


def serialize_row(row):
    """Convert a PyMySQL dict row into JSON-friendly values (ISO-8601 UTC dates)."""
    if not row:
        return None
    result = {}
    for key, value in row.items():
        if isinstance(value, datetime):
            value = value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")
        result[key] = value
    return result


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def text_field(data: dict, name: str) -> str:
    """Return a trimmed string field, or an empty string for missing/non-string values."""
    value = data.get(name)
    return value.strip() if isinstance(value, str) else ""


def parse_positive_int(value):
    """Accept positive integers as JSON numbers or digit-only strings."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value > 0 else None
    if isinstance(value, str) and re.fullmatch(r"[0-9]+", value.strip()):
        parsed = int(value.strip())
        return parsed if parsed > 0 else None
    return None


def parse_bounded_int(value, minimum: int, maximum: int):
    """Accept whole numbers (as JSON numbers or digit-only strings) within a range."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and re.fullmatch(r"[0-9]+", value.strip()):
        number = int(value.strip())
    else:
        return None
    return number if minimum <= number <= maximum else None


def wait_for_database() -> None:
    """Retry the initial database connection instead of crashing on a cold start.

    Docker Compose starts the backend only after the ``db`` healthcheck passes,
    but this retry loop also covers manual runs and slow database boots.
    """
    for attempt in range(1, DB_RETRY_ATTEMPTS + 1):
        connection = None
        try:
            connection = connect_db()
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            app.logger.info(
                "Connected to MySQL database '%s' at %s:%s",
                DB_CONFIG["database"],
                DB_CONFIG["host"],
                DB_CONFIG["port"],
            )
            return
        except pymysql.MySQLError as exc:
            app.logger.warning(
                "Database not ready (attempt %s/%s): %s",
                attempt,
                DB_RETRY_ATTEMPTS,
                exc,
            )
            if attempt < DB_RETRY_ATTEMPTS:
                time.sleep(DB_RETRY_DELAY)
        finally:
            if connection is not None:
                try:
                    connection.close()
                except Exception:  # pragma: no cover
                    pass

    app.logger.error(
        "Could not reach MySQL after %s attempts. The API will answer 503 "
        "until the database becomes available.",
        DB_RETRY_ATTEMPTS,
    )


# ---------------------------------------------------------------------------
# Response headers and error handlers
# ---------------------------------------------------------------------------

@app.after_request
def add_api_headers(response):
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(HTTPException)
def handle_http_exception(exc: HTTPException):
    messages = {
        400: "The request could not be understood.",
        404: "The requested API endpoint was not found.",
        405: "The HTTP method is not allowed for this endpoint.",
    }
    message = messages.get(exc.code, exc.description or "HTTP error.")
    return api_error(message, exc.code or 500)


@app.errorhandler(pymysql.MySQLError)
def handle_database_error(exc):
    app.logger.error("Database error: %s", exc)
    if isinstance(exc, (pymysql.err.OperationalError, pymysql.err.InterfaceError)):
        return api_error(
            "The database is temporarily unavailable. Please try again in a moment.",
            503,
        )
    return api_error("A database error occurred while processing the request.", 500)


@app.errorhandler(Exception)
def handle_unexpected_error(exc):
    app.logger.exception("Unhandled server error: %s", exc)
    return api_error("An unexpected server error occurred.", 500)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health():
    try:
        db = get_db()
        with db.cursor() as cursor:
            cursor.execute("SELECT 1 AS ok")
            cursor.fetchone()
    except pymysql.MySQLError as exc:
        app.logger.warning("Health check failed: %s", exc)
        return (
            jsonify(
                {
                    "status": "error",
                    "service": "course-registration-api",
                    "database": "disconnected",
                    "timestamp": utc_now_iso(),
                }
            ),
            503,
        )

    return (
        jsonify(
            {
                "status": "ok",
                "service": "course-registration-api",
                "database": "connected",
                "timestamp": utc_now_iso(),
            }
        ),
        200,
    )


# ---------------------------------------------------------------------------
# Students
# ---------------------------------------------------------------------------

@app.get("/api/students")
def list_students():
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(STUDENT_SELECT + " ORDER BY s.full_name ASC, s.id ASC")
        students = [serialize_row(row) for row in cursor.fetchall()]
    return jsonify({"students": students}), 200


@app.post("/api/students")
def create_student():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return api_error("Request body must be a JSON object.", 400)

    full_name = text_field(data, "full_name")
    email = text_field(data, "email")
    student_number = text_field(data, "student_number")
    major = text_field(data, "major")

    if not full_name:
        return api_error("Full name is required.", 400)
    if len(full_name) > 120:
        return api_error("Full name must be 120 characters or fewer.", 400)
    if not email:
        return api_error("Email is required.", 400)
    if len(email) > 190:
        return api_error("Email must be 190 characters or fewer.", 400)
    if not EMAIL_PATTERN.match(email):
        return api_error("Please provide a valid email address.", 400)
    if not student_number:
        return api_error("Student number is required.", 400)
    if len(student_number) > 40:
        return api_error("Student number must be 40 characters or fewer.", 400)
    if not major:
        return api_error("Major is required.", 400)
    if len(major) > 120:
        return api_error("Major must be 120 characters or fewer.", 400)

    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO students (full_name, email, student_number, major)
                VALUES (%s, %s, %s, %s)
                """,
                (full_name, email, student_number, major),
            )
            student_id = cursor.lastrowid
            cursor.execute(STUDENT_SELECT + " WHERE s.id = %s", (student_id,))
            student = serialize_row(cursor.fetchone())
        db.commit()
    except pymysql.err.IntegrityError as exc:
        db.rollback()
        if exc.args and exc.args[0] == 1062:
            return api_error(
                "A student with this email or student number already exists.",
                409,
            )
        raise
    except pymysql.MySQLError:
        db.rollback()
        raise

    return (
        jsonify({"message": "Student added successfully.", "student": student}),
        201,
    )


# ---------------------------------------------------------------------------
# Courses
# ---------------------------------------------------------------------------

@app.get("/api/courses")
def list_courses():
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(COURSE_SELECT + " ORDER BY c.course_code ASC, c.id ASC")
        courses = [serialize_row(row) for row in cursor.fetchall()]
    return jsonify({"courses": courses}), 200


@app.post("/api/courses")
def create_course():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return api_error("Request body must be a JSON object.", 400)

    course_code = text_field(data, "course_code")
    title = text_field(data, "title")
    instructor = text_field(data, "instructor")
    credits = parse_bounded_int(data.get("credits"), 1, 12)
    capacity = parse_bounded_int(data.get("capacity"), 1, 1000)

    if not course_code:
        return api_error("Course code is required.", 400)
    if len(course_code) > 20:
        return api_error("Course code must be 20 characters or fewer.", 400)
    if not title:
        return api_error("Course title is required.", 400)
    if len(title) > 150:
        return api_error("Course title must be 150 characters or fewer.", 400)
    if not instructor:
        return api_error("Instructor name is required.", 400)
    if len(instructor) > 120:
        return api_error("Instructor name must be 120 characters or fewer.", 400)
    if credits is None:
        return api_error("Credits must be a whole number between 1 and 12.", 400)
    if capacity is None:
        return api_error("Capacity must be a whole number between 1 and 1000.", 400)

    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO courses (course_code, title, credits, capacity, instructor)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (course_code, title, credits, capacity, instructor),
            )
            course_id = cursor.lastrowid
            cursor.execute(COURSE_SELECT + " WHERE c.id = %s", (course_id,))
            course = serialize_row(cursor.fetchone())
        db.commit()
    except pymysql.err.IntegrityError as exc:
        db.rollback()
        if exc.args and exc.args[0] == 1062:
            return api_error("A course with this course code already exists.", 409)
        raise
    except pymysql.MySQLError:
        db.rollback()
        raise

    return (
        jsonify({"message": "Course added successfully.", "course": course}),
        201,
    )


# ---------------------------------------------------------------------------
# Registrations
# ---------------------------------------------------------------------------

@app.get("/api/registrations")
def list_registrations():
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(
            REGISTRATION_SELECT + " ORDER BY r.registered_at DESC, r.id DESC"
        )
        registrations = [serialize_row(row) for row in cursor.fetchall()]
    return jsonify({"registrations": registrations}), 200


@app.post("/api/registrations")
def create_registration():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return api_error("Request body must be a JSON object.", 400)

    student_id = parse_positive_int(data.get("student_id"))
    course_id = parse_positive_int(data.get("course_id"))
    if student_id is None or course_id is None:
        return api_error(
            "Both 'student_id' and 'course_id' must be positive integers.", 400
        )

    db = get_db()
    try:
        with db.cursor() as cursor:
            # Locking the course row serialises concurrent registrations for the
            # same course, so the capacity check below cannot be raced.
            cursor.execute(
                "SELECT id, title, capacity FROM courses WHERE id = %s FOR UPDATE",
                (course_id,),
            )
            course = cursor.fetchone()
            if course is None:
                db.rollback()
                return api_error("Course not found.", 404)

            cursor.execute("SELECT id FROM students WHERE id = %s", (student_id,))
            if cursor.fetchone() is None:
                db.rollback()
                return api_error("Student not found.", 404)

            cursor.execute(
                """
                SELECT id FROM registrations
                WHERE student_id = %s AND course_id = %s
                """,
                (student_id, course_id),
            )
            if cursor.fetchone() is not None:
                db.rollback()
                return api_error(
                    "This student is already registered in the selected course.",
                    409,
                )

            cursor.execute(
                "SELECT COUNT(*) AS total FROM registrations WHERE course_id = %s",
                (course_id,),
            )
            registered = cursor.fetchone()["total"]
            if registered >= course["capacity"]:
                db.rollback()
                return api_error(
                    'The course "%s" is full (capacity: %s). Choose another course.'
                    % (course["title"], course["capacity"]),
                    400,
                )

            cursor.execute(
                "INSERT INTO registrations (student_id, course_id) VALUES (%s, %s)",
                (student_id, course_id),
            )
            registration_id = cursor.lastrowid
            cursor.execute(
                REGISTRATION_SELECT + " WHERE r.id = %s", (registration_id,)
            )
            registration = serialize_row(cursor.fetchone())
        db.commit()
    except pymysql.err.IntegrityError as exc:
        db.rollback()
        if exc.args and exc.args[0] == 1062:
            return api_error(
                "This student is already registered in the selected course.",
                409,
            )
        raise
    except pymysql.MySQLError:
        db.rollback()
        raise

    return (
        jsonify(
            {
                "message": "Student registered successfully.",
                "registration": registration,
            }
        ),
        201,
    )


@app.delete("/api/registrations/<int:registration_id>")
def delete_registration(registration_id: int):
    db = get_db()
    try:
        with db.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM registrations WHERE id = %s",
                (registration_id,),
            )
            if cursor.fetchone() is None:
                db.rollback()
                return api_error("Registration not found.", 404)
            cursor.execute(
                "DELETE FROM registrations WHERE id = %s",
                (registration_id,),
            )
        db.commit()
    except pymysql.MySQLError:
        db.rollback()
        raise

    return (
        jsonify(
            {
                "message": "Registration cancelled successfully.",
                "id": registration_id,
            }
        ),
        200,
    )


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------

# Wait for MySQL when the application is imported by Gunicorn (with --preload
# this runs once in the master process before any workers are forked).
wait_for_database()


if __name__ == "__main__":
    # Local development entry point; in Docker, Gunicorn serves the app instead.
    app.run(host="0.0.0.0", port=_env_int("PORT", 5000), debug=False)
