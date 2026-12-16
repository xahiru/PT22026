# Homework 6 - Multi-Container Application Using Docker Compose

**TaskFlow** is a complete task management application built with three separate containers:

- an **Nginx** frontend serving the static web interface,
- a **Flask** REST API backed by Gunicorn,
- a **MySQL** database for persistent task storage.

## Architecture

```text
Homework 6/
├── docker-compose.yml
├── .env.example
├── backend/
│   ├── Dockerfile
│   ├── app.py
│   └── requirements.txt
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── favicon.svg
├── db/
│   └── init/
│       └── 01-schema.sql
├── screenshots/
│   ├── taskflow-ui.png
│   ├── taskflow-edit.png
│   └── docker-compose-ps.png
└── README.md
```

### Services

| Service | Image | Purpose | Host port |
| --- | --- | --- | --- |
| `frontend` | Built from `frontend/Dockerfile` (`nginx:1.27-alpine`) | Serves the web UI and reverse-proxies `/api/` to the backend | `8085` |
| `backend` | Built from `backend/Dockerfile` (`python:3.11-slim`) | Flask REST API, run by Gunicorn on port `5000` | internal only |
| `db` | `mysql:8.0` | MySQL database with a persistent volume | internal only |

### Networking

All three services are attached to the `homework6_app_net` bridge network. The frontend reaches the
backend through the Docker service name `backend`, and the backend reaches MySQL through the service
name `db`. The browser only talks to the frontend on port `8085`; Nginx forwards `/api/` requests to
`backend:5000`.

### Persistence and configuration

- The `db_data` named volume stores MySQL data.
- `db/init/01-schema.sql` creates the `tasks` table and inserts five sample tasks on the first start.
- Database credentials are passed as environment variables. The defaults work out of the box, and
  `.env.example` shows the values that can be copied to `.env` to override them.
- MySQL and the backend have health checks. The frontend starts only after the backend is healthy.
- The backend also retries the database connection and creates the `tasks` table if it does not
  exist.

## Run the application

```bash
docker compose up -d --build
docker compose ps
```

Open <http://localhost:8085>.

To start from a clean database:

```bash
docker compose down -v
docker compose up -d --build
```

## Features

- Create a task with a title, description, priority, status and due date.
- View all tasks with counters for total, to do, in progress and done.
- Filter tasks by status.
- Change a task's status directly from its card.
- Edit a task by loading it into the form.
- Delete a task with a confirmation prompt.
- Data is stored in MySQL and remains available after the containers are restarted.

### REST API

| Method | Route | Description |
| --- | --- | --- |
| `GET` | `/api/tasks` | List all tasks |
| `GET` | `/api/tasks/:id` | Get one task |
| `POST` | `/api/tasks` | Create a task |
| `PUT` / `PATCH` | `/api/tasks/:id` | Update a task |
| `DELETE` | `/api/tasks/:id` | Delete a task |
| `GET` | `/health` | Health check (proxied by the frontend) |

Example request:

```bash
curl -X POST http://localhost:8085/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Review the Docker files","description":"Check ports, volumes and health checks","priority":"high","status":"todo","due_date":"2026-12-30"}'
```

## Tasks performed

### Build and start all containers

```bash
docker compose up -d --build
docker compose ps
```

The command builds the frontend and backend images, creates the database, waits for MySQL and the
backend to become healthy, and starts the frontend on port `8085`.

### Verify communication between the layers

The UI loads its tasks from `GET /api/tasks` through Nginx. The database query in the terminal
screenshot returns the same five tasks that are displayed in the browser, demonstrating the full
frontend → backend → database path.

### Stop and restart the entire application

```bash
docker compose stop
docker compose start
```

After the restart, all three containers came back and the five task records were still present.

### Inspect containers and logs

```bash
docker compose ps
docker compose logs backend
docker compose logs frontend
docker compose logs db
```

The terminal screenshot shows the three running containers, recent backend request logs and the
tasks stored in MySQL.

### Frontend and API flow verification

The UI was tested end to end with a headless browser: create a task, edit it, change its status and
delete it. The REST API was also tested directly with `POST`, `PATCH` and `DELETE` requests.

## Screenshots

### TaskFlow web interface

![TaskFlow task management UI](screenshots/taskflow-ui.png)

### Editing a task

![Editing a task in TaskFlow](screenshots/taskflow-edit.png)

### Containers, logs and MySQL records

![Docker Compose services, backend logs and MySQL tasks](screenshots/docker-compose-ps.png)

## Notes

- The database credentials in `.env.example` are local demo values for this training exercise.
- The five sample tasks are inserted only when the `db_data` volume is created for the first time.
- The frontend is plain HTML, CSS and JavaScript with no build step; Nginx serves it directly.
