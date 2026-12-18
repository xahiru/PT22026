# Homework 6 - Multi-Container Application Using Docker Compose

Student: ANSARI MOHAMMAD ESA (ID 20243120082)

**Application: Task Management** - add, edit, complete, search and delete tasks.
Three containers started by one `docker-compose.yml`:

| Service | Container | Image | Technology | Host port |
|---|---|---|---|---|
| `frontend` | `hw6-frontend` | `task-frontend:1.0` | HTML / CSS / JavaScript served by Nginx | **8085** |
| `backend`  | `hw6-backend`  | `task-backend:1.0`  | Python 3.11, FastAPI (REST API) | **8086** |
| `db`       | `hw6-mysql`    | `mysql:8.0`         | MySQL 8, data in volume `db_data` | none (internal only) |

## Architecture

```
 Browser
   |  http://localhost:8085                      http://localhost:8086
   v                                              ^   (fetch from JavaScript, CORS allowed)
+--------------+                                  |
|  frontend    |  serves index.html, app.js ------+
|  (Nginx :80) |
+--------------+        +----------------+  SQL (port 3306, only inside the network)  +-------------+
                        |   backend      | -----------------------------------------> |     db      |
   Docker network       | (FastAPI :8000)|              host name "db"                | (MySQL 8)   |
   "hw6_net"  ----------+----------------+--------------------------------------------+-------------+
                                                                                        |
                                                                              volume "db_data" (persistent)
```

- **Network:** all three containers are on the user-defined bridge network `hw6_net`. They find each other by service name (the backend connects to host `db`).
- **Volume:** `db_data` stores `/var/lib/mysql`, so tasks survive `docker compose down` and `up`.
- **Environment variables:** passwords, database name and ports come from `.env` (never committed). Only `.env.example` is in the repository. The frontend reads `API_BASE_URL` at container start; the backend reads `DB_*` and `CORS_ORIGINS`.
- **Startup order:** `db` has a healthcheck; `backend` waits for `db` to be healthy; `frontend` waits for `backend` to be healthy (`depends_on: condition: service_healthy`).
- **Security:** MySQL has no published port; the backend runs as a non-root user; all SQL uses parameters (no string concatenation of user input); the UI inserts text with `textContent` (no HTML injection).

## Requirements checklist
- [x] Frontend: HTML/CSS/JavaScript (`frontend/src`)
- [x] Backend: REST API with FastAPI (`backend/app`)
- [x] Database: MySQL 8 (`db/init.sql`)
- [x] Separate containers for frontend, backend and database
- [x] One `docker-compose.yml` configures all services
- [x] Docker network for container communication (`hw6_net`)
- [x] Docker volume persists database records (`db_data`)
- [x] Environment variables for credentials and configuration (`.env.example`)

## Tasks checklist
- [x] Build and start all containers with Docker Compose
- [x] Verify frontend <-> backend <-> database communication
- [x] Access the application in a browser
- [x] Stop and restart the entire application
- [x] Verify database records are preserved
- [x] Demonstrate viewing container logs and inspecting running containers

## Deliverables checklist
- [x] Complete source code
- [x] Dockerfiles (`frontend/Dockerfile`, `backend/Dockerfile`)
- [x] `docker-compose.yml`
- [x] Screenshots of the running multi-container application (`screenshots/`)

## Folder layout

```
homework6-multicontainer/
  docker-compose.yml
  .env.example            <- copy to .env and set passwords (.env is NOT committed)
  db/init.sql             <- table + 3 sample tasks (first start only)
  backend/
    Dockerfile  requirements.txt
    app/main.py  app/database.py  app/schemas.py
  frontend/
    Dockerfile
    nginx/default.conf
    templates/config.js.template   <- becomes config.js from API_BASE_URL at start
    src/index.html  style.css  app.js
  screenshots/
```

## How to run (PowerShell)

```powershell
cd <path>\week15\homework6-multicontainer
Copy-Item .env.example .env          # then open .env and set your own passwords
docker compose up -d --build         # build 2 images, start 3 containers
docker compose ps                    # wait until all three say "healthy"
```

Open **http://localhost:8085** (application) and **http://localhost:8086/docs** (API documentation).

## REST API

| Method | URL | Purpose |
|---|---|---|
| GET | `/health` | API + database check (HTTP 503 if the DB is down) |
| GET | `/stats` | totals for the dashboard |
| GET | `/tasks?status=all\|open\|done&q=text` | list / filter / search |
| POST | `/tasks` | create (`title` required, `priority`, `due_date`, `description`) |
| GET | `/tasks/{id}` | read one |
| PATCH | `/tasks/{id}` | change some fields (e.g. `completed`) |
| DELETE | `/tasks/{id}` | delete |

Validation: blank or over-long titles, unknown priorities and bad dates are rejected with HTTP 422; unknown ids give 404.

## Test commands

```powershell
# 1. API and database health
Invoke-RestMethod http://localhost:8086/health

# 2. Create, list, complete, delete through the API
Invoke-RestMethod -Uri http://localhost:8086/tasks -Method Post -ContentType "application/json" -Body '{"title":"Created from PowerShell","priority":"high"}'
Invoke-RestMethod http://localhost:8086/tasks | Format-Table id, title, priority, completed
Invoke-RestMethod -Uri http://localhost:8086/tasks/<ID> -Method Patch   # <ID> = an id from the list above -ContentType "application/json" -Body '{"completed":true}'

# 3. Prove the data is really in MySQL (SQL is piped in, so PowerShell quoting cannot break it)
"SELECT id, title, priority, completed FROM tasks;" | docker compose exec -T db sh -c 'mysql -u$MYSQL_USER -p$MYSQL_PASSWORD $MYSQL_DATABASE'

# 4. Service-name DNS inside the network (backend resolves "db")
docker compose exec backend python -c "import socket;print(socket.gethostbyname('db'))"
```

## Logs and inspect (safe versions - they do not print passwords)

```powershell
docker compose logs --tail 40 backend
docker compose logs frontend            # shows the envsubst line that created config.js
docker compose logs db --tail 15

docker inspect hw6-mysql --format "{{json .Mounts}}"                       # the volume
docker inspect hw6-backend --format "{{.State.Health.Status}} {{.HostConfig.PortBindings}}"
docker network inspect taskmgr-hw6_hw6_net --format "{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}"
docker volume ls
```

> Do **not** screenshot a plain `docker inspect hw6-backend` or `hw6-mysql`: the `Env` section contains the database password.

## Stop / restart / persistence test

```powershell
docker compose stop                  # stops the 3 containers (data kept)
docker compose ps -a
docker compose start                 # same containers come back
docker compose ps

docker compose down                  # removes containers and network, KEEPS the volume
docker compose up -d                 # new containers, same data
```

Refresh http://localhost:8085: every task you created is still there. Never use `docker compose down -v` for this test - `-v` deletes the volume.

## Screenshots

Save as PNG in `screenshots/` with these names. The terminal screenshots must show the command and its output.

| File | Shows |
|---|---|
| `hw6-01-compose-up.png` | `docker compose up -d --build` finishing, all three containers Started/Healthy |
| `hw6-02-compose-ps.png` | `docker compose ps`: three services healthy, ports 8085 and 8086, db shows only `3306/tcp` |
| `hw6-03-browser-initial.png` | http://localhost:8085 with the sample tasks and green API / Database pills |
| `hw6-04-browser-crud.png` | tasks you added, edited and ticked in the browser |
| `hw6-05-api-docs.png` | http://localhost:8086/docs |
| `hw6-06-api-calls.png` | `Invoke-RestMethod` health, create and list |
| `hw6-06b-api-404.png` | PATCH of a task id that does not exist returns 404 (error handling) |
| `hw6-07-database-rows.png` | the SELECT through `docker compose exec` showing the same rows as the browser |
| `hw6-08-logs.png` | `docker compose logs` for backend (task created / PATCH lines) and frontend (envsubst line) |
| `hw6-09-inspect.png` | Mounts, health, ports and network inspect (safe commands above) |
| `hw6-10-stop-start.png` | `docker compose stop`, `ps -a`, `start`, `ps` |
| `hw6-11-down-up.png` | `docker compose down` then `docker compose up -d` (no `-v`) |
| `hw6-12-persisted.png` | browser after the restart: same tasks as before |

## Verified
Built and run with Docker Desktop on Windows 11: all three containers healthy, tasks added, edited, completed and deleted in the browser, data kept after `docker compose stop`/`start` and after `docker compose down`/`up -d`. A request for a task that does not exist returns HTTP 404 (`hw6-06b-api-404.png`).

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `required variable MYSQL_PASSWORD is missing` | You did not create `.env`. Run `Copy-Item .env.example .env`. |
| Page shows "Cannot reach the API" | Backend not healthy yet (`docker compose ps`), or `API_BASE_URL` in `.env` does not match the backend port. |
| Browser console shows a CORS error | Open the app at exactly `http://localhost:8085` (or add your origin to `CORS_ORIGINS`) and recreate: `docker compose up -d`. |
| `port is already allocated` | Change `FRONTEND_PORT` / `BACKEND_PORT` in `.env` (and `API_BASE_URL`, `CORS_ORIGINS` to match). |
| Changed the MySQL password in `.env` but login still fails | MySQL only reads the passwords the first time the volume is created. Either put the old password back or wipe the volume with `docker compose down -v` (deletes all tasks). |
