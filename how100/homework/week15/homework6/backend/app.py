import os
import time
import logging

import pymysql
from flask import Flask, jsonify, request


# --------------------------------------------------
# Application Configuration
# --------------------------------------------------

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_HOST = os.getenv("DB_HOST", "database")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "task_management")
DB_USER = os.getenv("DB_USER", "task_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")


# --------------------------------------------------
# Database Connection
# --------------------------------------------------

def get_connection():
    """Create and return a MySQL database connection."""

    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
        autocommit=True
    )


# --------------------------------------------------
# Wait Until Database Is Ready
# --------------------------------------------------

def wait_for_database():
    """Retry the database connection until MySQL is ready."""

    max_attempts = 30

    for attempt in range(1, max_attempts + 1):
        try:
            connection = get_connection()

            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

            connection.close()

            logger.info("Database connection successful.")
            return

        except Exception as error:
            logger.warning(
                "Database connection attempt %s/%s failed: %s",
                attempt,
                max_attempts,
                error
            )

            if attempt < max_attempts:
                time.sleep(2)

    raise RuntimeError("Could not connect to the MySQL database.")


# --------------------------------------------------
# Health Check API
# --------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health_check():
    """Check whether the backend and database are working."""

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

        return jsonify({
            "status": "healthy",
            "message": "Backend and database are connected."
        }), 200

    except Exception as error:
        logger.exception("Health check failed: %s", error)

        return jsonify({
            "status": "unhealthy",
            "message": "Database connection failed."
        }), 503

    finally:
        if connection:
            connection.close()


# --------------------------------------------------
# Get All Tasks
# --------------------------------------------------

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    """Return all tasks from the database."""

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    id,
                    title,
                    description,
                    status
                FROM tasks
                ORDER BY created_at DESC
            """)

            tasks = cursor.fetchall()

        return jsonify({
            "success": True,
            "tasks": tasks
        }), 200

    except Exception as error:
        logger.exception("Error retrieving tasks: %s", error)

        return jsonify({
            "success": False,
            "message": "Could not retrieve tasks."
        }), 500

    finally:
        if connection:
            connection.close()


# --------------------------------------------------
# Add New Task
# --------------------------------------------------

@app.route("/api/tasks", methods=["POST"])
def create_task():
    """Create a new task."""

    connection = None

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Invalid JSON request."
            }), 400

        title = data.get("title", "").strip()
        description = data.get("description", "").strip()
        status = data.get("status", "pending")

        # Validate title
        if not title:
            return jsonify({
                "success": False,
                "message": "Task title is required."
            }), 400

        if len(title) > 200:
            return jsonify({
                "success": False,
                "message": "Task title cannot exceed 200 characters."
            }), 400

        # Validate status
        if status not in ["pending", "completed"]:
            return jsonify({
                "success": False,
                "message": "Invalid task status."
            }), 400

        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO tasks (title, description, status)
                VALUES (%s, %s, %s)
            """, (title, description, status))

            task_id = cursor.lastrowid

            cursor.execute("""
                SELECT id, title, description, status
                FROM tasks
                WHERE id = %s
            """, (task_id,))

            new_task = cursor.fetchone()

        return jsonify({
            "success": True,
            "message": "Task created successfully.",
            "task": new_task
        }), 201

    except Exception as error:
        logger.exception("Error creating task: %s", error)

        return jsonify({
            "success": False,
            "message": "Could not create task."
        }), 500

    finally:
        if connection:
            connection.close()


# --------------------------------------------------
# Update Existing Task
# --------------------------------------------------

@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Update an existing task."""

    connection = None

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Invalid JSON request."
            }), 400

        connection = get_connection()

        with connection.cursor() as cursor:

            # Check whether the task exists
            cursor.execute("""
                SELECT id, title, description, status
                FROM tasks
                WHERE id = %s
            """, (task_id,))

            existing_task = cursor.fetchone()

            if not existing_task:
                return jsonify({
                    "success": False,
                    "message": "Task not found."
                }), 404

            # Keep existing values when a field is not provided
            title = data.get(
                "title",
                existing_task["title"]
            )

            description = data.get(
                "description",
                existing_task["description"]
            )

            status = data.get(
                "status",
                existing_task["status"]
            )

            if not isinstance(title, str):
                return jsonify({
                    "success": False,
                    "message": "Invalid task title."
                }), 400

            if not isinstance(description, str):
                return jsonify({
                    "success": False,
                    "message": "Invalid task description."
                }), 400

            title = title.strip()
            description = description.strip()

            if not title:
                return jsonify({
                    "success": False,
                    "message": "Task title is required."
                }), 400

            if len(title) > 200:
                return jsonify({
                    "success": False,
                    "message": "Task title cannot exceed 200 characters."
                }), 400

            if status not in ["pending", "completed"]:
                return jsonify({
                    "success": False,
                    "message": "Invalid task status."
                }), 400

            # Update task
            cursor.execute("""
                UPDATE tasks
                SET
                    title = %s,
                    description = %s,
                    status = %s
                WHERE id = %s
            """, (title, description, status, task_id))

            # Get updated task
            cursor.execute("""
                SELECT id, title, description, status
                FROM tasks
                WHERE id = %s
            """, (task_id,))

            updated_task = cursor.fetchone()

        return jsonify({
            "success": True,
            "message": "Task updated successfully.",
            "task": updated_task
        }), 200

    except Exception as error:
        logger.exception("Error updating task: %s", error)

        return jsonify({
            "success": False,
            "message": "Could not update task."
        }), 500

    finally:
        if connection:
            connection.close()


# --------------------------------------------------
# Delete Task
# --------------------------------------------------

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task from the database."""

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT id
                FROM tasks
                WHERE id = %s
            """, (task_id,))

            existing_task = cursor.fetchone()

            if not existing_task:
                return jsonify({
                    "success": False,
                    "message": "Task not found."
                }), 404

            cursor.execute("""
                DELETE FROM tasks
                WHERE id = %s
            """, (task_id,))

        return jsonify({
            "success": True,
            "message": "Task deleted successfully."
        }), 200

    except Exception as error:
        logger.exception("Error deleting task: %s", error)

        return jsonify({
            "success": False,
            "message": "Could not delete task."
        }), 500

    finally:
        if connection:
            connection.close()


# --------------------------------------------------
# Run Flask Application
# --------------------------------------------------

if __name__ == "__main__":

    wait_for_database()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )