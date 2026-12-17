# Homework 6: Task Management System (multi-container, Docker Compose)

A small task manager made of three containers defined in one `docker-compose.yml`:

| Service | Image | Role | Port |
|---|---|---|---|
| `frontend` | nginx:alpine | HTML/CSS/JavaScript UI; forwards `/api/` calls to the backend | 8082 |
| `backend` | python:3.11-slim | Flask REST API (gunicorn) | 5001 (also reachable only inside the network as `backend:5000`) |
| `db` | mysql:8.0 | MySQL database | not published (reachable as `db:3306`) |

- All services are on the Docker network `task-net` and find each other by service name.
- Database records are stored in the named volume `task_db_data`.
- Credentials and settings are environment variables with defaults in `docker-compose.yml`
  (override them with a `.env` file, see `.env.example`).

## Run

    docker compose up -d --build
    docker compose ps

Open http://localhost:8082

## API

| Method | Path | Description |
|---|---|---|
| GET | /api/health | Backend and database status |
| GET | /api/tasks | List tasks |
| POST | /api/tasks | Create a task (`title`, `description`, `status`) |
| PUT | /api/tasks/<id> | Update a task |
| DELETE | /api/tasks/<id> | Delete a task |

`status` is one of `todo`, `in_progress`, `done`.

## Useful commands

    docker compose logs backend        # view logs
    docker compose logs -f             # follow all logs
    docker inspect task-backend        # inspect a container
    docker network inspect homework6-task-manager_task-net
    docker compose down                # stop (data is kept in the volume)
    docker compose up -d               # start again
    docker compose down -v             # stop AND delete the database volume
