# Homework 6 - Multi-Container Application Using Docker Compose

Student: NEHAL_20243120040
Chosen application: **Task Management System**

## Architecture

```
Browser --> frontend (Nginx, HTML/CSS/JS)  --/api-->  backend (Flask REST API)  -->  database (MySQL 8.0)
            port 8082 on the host              frontend-net                  backend-net     volume tms_db_data
```

| Service | Image / build | Role |
|---------|---------------|------|
| `frontend` | `./frontend` (nginx:alpine) | Serves the web interface; proxies `/api/*` to `backend:5000` |
| `backend` | `./backend` (python:3.11-slim, Flask + PyMySQL, gunicorn) | REST API: list / create / update / delete tasks |
| `database` | `mysql:8.0` | Stores tasks; `db/init.sql` creates the table on first start |

- **Networking:** two Docker networks. `frontend-net` connects frontend and backend;
  `backend-net` connects backend and database, so the database is not reachable from the frontend.
- **Persistence:** named volume `tms_db_data` -> `/var/lib/mysql`.
- **Configuration:** credentials and connection settings are environment variables set in
  `docker-compose.yml` (`MYSQL_*` for the database, `DB_*` for the backend; demo values for local use only).

## REST API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | API + database status |
| GET | `/api/tasks` | List tasks |
| POST | `/api/tasks` | Create `{title, description, priority}` |
| PUT | `/api/tasks/<id>` | Update `title`, `description`, `priority` or `status` (`todo`, `in_progress`, `done`) |
| DELETE | `/api/tasks/<id>` | Delete a task |

## Commands

```bash
# Build and start all containers
docker compose up -d --build

# Inspect running containers and networks
docker compose ps
docker network ls
docker inspect tms-backend

# Open the application: http://localhost:8082

# Verify frontend -> backend -> database
curl http://localhost:8082/api/health

# View container logs
docker compose logs backend
docker logs tms-frontend

# Stop and restart the entire application (data is kept in the volume)
docker compose down
docker compose up -d
curl http://localhost:8082/api/tasks
```

## Screenshots

See the `screenshots/` folder.
