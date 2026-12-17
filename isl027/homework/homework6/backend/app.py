import os

import mysql.connector
from flask import Flask, jsonify, request
from mysql.connector import Error, IntegrityError

app = Flask(__name__)


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "coursehub"),
        user=os.getenv("DB_USER", "coursehub"),
        password=os.getenv("DB_PASSWORD", ""),
        connection_timeout=5,
    )


def close_db(cursor=None, connection=None):
    if cursor:
        cursor.close()
    if connection:
        connection.close()


@app.get("/health")
def health():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        return jsonify(status="healthy", database="connected"), 200
    except Error:
        app.logger.exception("Health check failed")
        return jsonify(status="unhealthy"), 503
    finally:
        close_db(cursor, connection)

@app.get("/api/students")
def get_students():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, student_number, name, email "
            "FROM students ORDER BY student_number"
        )
        return jsonify(cursor.fetchall()), 200
    except Error:
        app.logger.exception("Student retrieval failed")
        return jsonify(error="Database operation failed."), 503
    finally:
        close_db(cursor, connection)


@app.post("/api/students")
def add_student():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="JSON object required."), 400

    fields = [
        data.get("student_number"),
        data.get("name"),
        data.get("email"),
    ]

    if not all(isinstance(v, str) and v.strip() for v in fields):
        return jsonify(error="All fields are required."), 400

    number, name, email = [v.strip() for v in fields]
    email = email.lower()

    if len(number) > 30 or len(name) > 100 or len(email) > 150:
        return jsonify(error="Field length exceeded."), 400

    if "@" not in email:
        return jsonify(error="Invalid email address."), 400

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO students (student_number, name, email) "
            "VALUES (%s, %s, %s)",
            (number, name, email),
        )
        student_id = cursor.lastrowid
        connection.commit()
        return jsonify(
            id=student_id,
            student_number=number,
            name=name,
            email=email,
        ), 201
    except IntegrityError:
        if connection:
            connection.rollback()
        return jsonify(error="Student number or email already exists."), 409
    except Error:
        if connection:
            connection.rollback()
        app.logger.exception("Student creation failed")
        return jsonify(error="Database operation failed."), 503
    finally:
        close_db(cursor, connection)


@app.get("/api/courses")
def get_courses():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.id, c.course_code, c.title,
                   c.instructor, c.credits, c.capacity,
                   COUNT(r.id) AS enrolled,
                   GREATEST(c.capacity - COUNT(r.id), 0)
                       AS available_seats
            FROM courses c
            LEFT JOIN registrations r ON r.course_id = c.id
            GROUP BY c.id, c.course_code, c.title,
                     c.instructor, c.credits, c.capacity
            ORDER BY c.course_code
        """)
        return jsonify(cursor.fetchall()), 200
    except Error:
        app.logger.exception("Course retrieval failed")
        return jsonify(error="Database operation failed."), 503
    finally:
        close_db(cursor, connection)


@app.get("/api/registrations")
def get_registrations():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT r.id, r.registered_at,
                   s.id AS student_id,
                   s.student_number,
                   s.name AS student_name,
                   c.id AS course_id,
                   c.course_code,
                   c.title AS course_title
            FROM registrations r
            JOIN students s ON s.id = r.student_id
            JOIN courses c ON c.id = r.course_id
            ORDER BY r.id DESC
        """)
        return jsonify(cursor.fetchall()), 200
    except Error:
        app.logger.exception("Registration retrieval failed")
        return jsonify(error="Database operation failed."), 503
    finally:
        close_db(cursor, connection)


@app.post("/api/registrations")
def register_course():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify(error="JSON object required."), 400

    try:
        student_id = int(data.get("student_id"))
        course_id = int(data.get("course_id"))
        if student_id <= 0 or course_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify(error="Valid student_id and course_id required."), 400

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        connection.start_transaction()

        cursor.execute(
            "SELECT id, capacity FROM courses "
            "WHERE id = %s FOR UPDATE",
            (course_id,),
        )
        course = cursor.fetchone()

        if course is None:
            connection.rollback()
            return jsonify(error="Course not found."), 404

        cursor.execute(
            "SELECT id FROM students WHERE id = %s",
            (student_id,),
        )
        if cursor.fetchone() is None:
            connection.rollback()
            return jsonify(error="Student not found."), 404

        cursor.execute(
            "SELECT COUNT(*) AS enrolled FROM registrations "
            "WHERE course_id = %s",
            (course_id,),
        )
        enrolled = cursor.fetchone()["enrolled"]

        if enrolled >= course["capacity"]:
            connection.rollback()
            return jsonify(error="Course is full."), 409

        cursor.execute(
            "INSERT INTO registrations (student_id, course_id) "
            "VALUES (%s, %s)",
            (student_id, course_id),
        )
        registration_id = cursor.lastrowid
        connection.commit()

        return jsonify(
            message="Registration successful.",
            registration_id=registration_id,
            student_id=student_id,
            course_id=course_id,
        ), 201

    except IntegrityError:
        if connection:
            connection.rollback()
        return jsonify(
            error="Student already registered in this course."
        ), 409
    except Error:
        if connection:
            connection.rollback()
        app.logger.exception("Registration failed")
        return jsonify(error="Database operation failed."), 503
    finally:
        close_db(cursor, connection)


@app.delete("/api/registrations/<int:registration_id>")
def cancel_registration(registration_id):
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM registrations WHERE id = %s",
            (registration_id,),
        )

        if cursor.rowcount == 0:
            connection.rollback()
            return jsonify(error="Registration not found."), 404

        connection.commit()
        return jsonify(message="Registration cancelled."), 200

    except Error:
        if connection:
            connection.rollback()
        app.logger.exception("Cancellation failed")
        return jsonify(error="Database operation failed."), 503
    finally:
        close_db(cursor, connection)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
