# Homework 6 — Multi-Container Student Course Registration System

| | |
|---|---|
| **Student** | Mhania Hatim |
| **Student ID** | 20243120016 |
| **Assignment** | Homework 6 — Multi-Container Application Using Docker Compose |
| **Chosen application** | Student Course Registration System |
| **Default URL** | <http://localhost:8083> |
| **Stack** | Nginx (HTML/CSS/JS) · Flask REST API · MySQL 8 · Docker Compose |

---

## 1. Overview

**CourseReg** is a complete web-based Student Course Registration System split into three
independent containers:

- **frontend** — a responsive single-page dashboard (sidebar navigation, stat cards, tables,
  cards and forms) served by Nginx. It is written in plain HTML, CSS and JavaScript with **no
  build step, no framework and no external CDN**.
- **backend** — a REST API built with **Flask**, served in production by **Gunicorn**, talking
  to MySQL through **PyMySQL** with parameterised SQL.
- **db** — a **MySQL 8.0** database initialised with a schema and sample data from `db/init.sql`.

What the application does:

- Dashboard with live statistics (students, courses, registrations), recent registrations and
  course-capacity bars.
- Students: list all students and add a new student (full name, email, unique student number, major).
- Courses: browse the course catalogue as cards with seat counts and add a new course
  (unique code, title, credits, capacity, instructor).
- Registrations: register an existing student in an existing course using two dropdowns, and
  cancel a registration. The list joins student and course details.
- Success and error messages are read from the API's JSON response and displayed as toasts.
- A **System online / offline** badge in the header is driven by `GET /api/health`, which checks
  real database connectivity.
- Registration rules enforced by the API: a student cannot be registered twice in the same
  course (`409`), and a full course cannot accept more students (`400`).
- All user-provided text is rendered with `textContent` / DOM nodes (never as raw HTML), and all
  SQL uses placeholders, so the usual injection/XSS paths are closed.

The stack works **out of the box** with no local `.env` file because `docker-compose.yml`
declares default values for every variable. Copy `.env.example` to `.env` only if you want to
override those defaults.

---

## 2. Architecture

```text
                              Browser
                    http://localhost:8083
                                 │
                                 ▼  (host port 8083 → container port 80)
┌─────────────────────────────────────────────────────────────────────────────┐
│ Docker user-defined bridge network:  app-network                            │
│                                                                             │
│   ┌───────────────────────────────┐        ┌─────────────────────────────┐  │
│   │ frontend                      │        │ backend                     │  │
│   │ nginx:1.27-alpine             │        │ python:3.12-slim            │  │
│   │ listens on :80                │ /api/* │ gunicorn + Flask on :5000   │  │
│   │ serves HTML/CSS/JS            │───────▶│ REST API (JSON)             │  │
│   │ reverse-proxies /api/ to      │ proxy  │ DB_HOST=db  DB_PORT=3306    │  │
│   │ http://backend:5000           │        └──────────────┬──────────────┘  │
│   │ (port 8083 published to host) │                       │ PyMySQL         │
│   └───────────────────────────────┘                       ▼                 │
│                                                    ┌─────────────────────┐  │
│                                                    │ db                  │  │
│                                                    │ mysql:8.0 on :3306  │  │
│                                                    │ database: course_reg│  │
│                                                    │ (no host port)      │  │
│                                                    └──────────┬──────────┘  │
└───────────────────────────────────────────────────────────────┼─────────────┘
                                                                │
                                          named volume: course_registration_mysql_data
                                          mounted at /var/lib/mysql
```

Key points:

- Only the frontend is published to the host (`8083:80`). The backend and database are **not**
  exposed on host ports; they are reached through the Docker network by service name:
  `frontend → backend:5000` (nginx proxy) and `backend → db:3306` (PyMySQL).
- `app-network` is an explicit **user-defined bridge** network. It gives containers embedded DNS,
  so the names `backend` and `db` resolve to the right container IPs.
- `db` is initialised with `db/init.sql` (mounted read-only at
  `/docker-entrypoint-initdb.d/init.sql`). The script runs **only on the first start**, when the
  MySQL data directory is empty.
- Data lives in the named volume `course_registration_mysql_data`, not in the container
  filesystem, so it survives `docker compose stop`, `start`, `restart` and `down` / `up`.
- Startup order is enforced with health checks: `backend` waits for `db` to be healthy,
  `frontend` waits for `backend` to be healthy. All three services define health checks.

### Request flow

1. The browser loads `http://localhost:8083` — Nginx serves `index.html`, `styles.css`, `app.js`.
2. The page's JavaScript calls relative URLs such as `GET /api/students`.
3. Nginx matches `location ^~ /api/` and proxies the request unchanged to `http://backend:5000/api/students`.
4. Flask runs parameterised SQL against MySQL using PyMySQL (`SELECT ... FROM students ...`).
5. Flask serialises rows to JSON and returns the right HTTP status code; the browser renders
   the data and shows `{ "error": "..." }` messages when a request fails.

---

## 3. Technology stack

| Layer | Technology | Version / notes |
|---|---|---|
| Frontend | HTML5, CSS3, vanilla JavaScript (ES2017+), inline SVG icons | No build step, no CDN, no framework |
| Web server | Nginx | `nginx:1.27-alpine`, serves static files + `/api/` reverse proxy |
| Backend | Python / Flask | Python 3.12, `Flask==3.0.3` |
| App server | Gunicorn | `gunicorn==23.0.0`, 2 workers × 2 threads, `--preload` |
| DB driver | PyMySQL + cryptography | `PyMySQL==1.1.1`, `cryptography==51.0.1` (needed for MySQL 8 auth) |
| Database | MySQL | `mysql:8.0`, InnoDB, `utf8mb4` / `utf8mb4_unicode_ci` |
| Containers | Docker + Docker Compose (v2) | Three services, one bridge network, one named volume |
| Frontend→backend | HTTP reverse proxy | Nginx `proxy_pass http://backend:5000` |
| Backend→database | TCP / MySQL protocol | `DB_HOST=db`, `DB_PORT=3306` |

---

## 4. Project structure

```text
homework6-multi-container/
├── docker-compose.yml          # 3 services, network app-network, volume, health checks
├── .env.example                # optional overrides (copy to .env)
├── .gitignore                  # ignores .env and Python/editor artifacts
├── README.md                   # this file
│
├── backend/
│   ├── app.py                  # Flask REST API: routes, validation, SQL, health check
│   ├── requirements.txt        # pinned Python dependencies
│   └── Dockerfile              # python:3.12-slim, non-root user, Gunicorn
│
├── db/
│   └── init.sql                # schema + seed data (5 students, 4 courses, 3 registrations)
│
├── frontend/
│   ├── index.html              # dashboard shell (sidebar, header, 4 views, forms, toasts)
│   ├── styles.css              # responsive design system
│   ├── app.js                  # API calls, rendering, validation, navigation, toasts
│   ├── nginx.conf              # static site + /api/ proxy + SPA fallback
│   └── Dockerfile              # nginx:1.27-alpine
│
└── screenshots/                # evidence captured from the running application (see section 9)
    └── .gitkeep
```

---

## 5. Environment variables

`docker-compose.yml` reads these variables from the shell or from an optional `.env` file and
falls back to the defaults shown below. Compose already passes the relevant values to each
container; the backend reads `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` from its
environment and never hard-codes credentials.

| Variable | Used by | Default | Purpose |
|---|---|---|---|
| `FRONTEND_PORT` | compose | `8083` | Host port mapped to the Nginx container's port 80 |
| `MYSQL_ROOT_PASSWORD` | db | `rootpass` | MySQL `root` password (used by the db health check) |
| `DB_NAME` | db, backend | `course_reg` | Database name (passed as `MYSQL_DATABASE` and `DB_NAME`) |
| `DB_USER` | db, backend | `course_user` | Application MySQL user (passed as `MYSQL_USER` and `DB_USER`) |
| `DB_PASSWORD` | db, backend | `course_pass` | Password for the application user |
| `DB_HOST` | backend | `db` (fixed in compose) | MySQL service hostname on the Docker network |
| `DB_PORT` | backend | `3306` (fixed in compose) | MySQL port inside the Docker network |

Optional backend-only tuning (read by `app.py`, defaults shown; not present in the compose
file, add them under `services.backend.environment` if needed):

| Variable | Default | Purpose |
|---|---|---|
| `DB_RETRY_ATTEMPTS` | `30` | Number of startup connection attempts before the API gives up waiting for MySQL |
| `DB_RETRY_DELAY` | `2` | Seconds between startup attempts |

> **Important:** the MySQL image applies `MYSQL_DATABASE`, `MYSQL_USER` and `MYSQL_PASSWORD`
> only when it initialises an **empty** data directory. Changing those values in `.env` after
> the volume has been created does not update the existing database/users. Also, `db/init.sql`
> contains `USE course_reg;`: if you change `DB_NAME`, update `db/init.sql` to match. For normal
> use, keep the defaults. To start fresh with new credentials, see
> [Troubleshooting](#10-troubleshooting).

To override the defaults:

```powershell
# PowerShell (Windows)
Copy-Item .env.example .env
notepad .env
docker compose up -d --build
```

```bash
# Bash (Linux / macOS)
cp .env.example .env
# edit .env, then
docker compose up -d --build
```

---

## 6. Quick start

**Prerequisites:** Docker Desktop (Windows/macOS) or Docker Engine + Compose v2 (Linux), with the
Docker daemon running. No local Python, Node.js, MySQL or npm is required — everything runs in
containers.

```powershell
# 0. Go to the project folder
cd homework6-multi-container

# 1. (Optional) override defaults
Copy-Item .env.example .env

# 2. Build images and start the three containers in the background
docker compose up -d --build

# 3. Wait until all three services are "healthy" (first start can take 30–60 s)
docker compose ps

# 4. Open the application in the default browser
Start-Process http://localhost:8083
```

On Linux/macOS use `open http://localhost:8083` (macOS) or `xdg-open http://localhost:8083`
(Linux) instead of `Start-Process`. The default address is:

**<http://localhost:8083>**

Frontend views have their own URLs (hash routing), which is handy for screenshots and bookmarks:

| View | URL |
|---|---|
| Dashboard | <http://localhost:8083/#dashboard> |
| Students | <http://localhost:8083/#students> |
| Courses | <http://localhost:8083/#courses> |
| Registrations | <http://localhost:8083/#registrations> |

Common lifecycle commands:

```powershell
docker compose ps                  # running containers + health + published ports
docker compose stop                # stop all containers (containers, network and volume remain)
docker compose start               # start them again
docker compose restart             # restart all containers
docker compose down                # remove containers + network, KEEP the named data volume
docker compose up -d               # recreate and start using the existing volume
docker compose up -d --build       # rebuild images after source changes
docker compose logs -f backend     # follow backend logs (Ctrl+C stops following)
docker compose down -v             # DANGER: also deletes the data volume (fresh database next time)
```

After the first successful start you should see 5 students, 4 courses and 3 registrations (the
seed data from `db/init.sql`).

---

## 7. REST API reference

Base URL (through the Nginx proxy): `http://localhost:8083/api`

All endpoints return JSON. Errors follow the shape `{"error": "human readable message"}` with an
appropriate status code.

| Method | Endpoint | Purpose | Request body | Success response |
|---|---|---|---|---|
| `GET` | `/api/health` | Service + database connectivity check | — | `200 {"status":"ok","service":"course-registration-api","database":"connected","timestamp":"..."}`; `503` with `database: "disconnected"` if MySQL is unreachable |
| `GET` | `/api/students` | List all students (with `registration_count`) | — | `200 {"students":[{...}]}` |
| `POST` | `/api/students` | Add a student | `{"full_name","email","student_number","major"}` | `201 {"message":"Student added successfully.","student":{...}}` |
| `GET` | `/api/courses` | List all courses (with `registered_count`) | — | `200 {"courses":[{...}]}` |
| `POST` | `/api/courses` | Add a course | `{"course_code","title","credits","capacity","instructor"}` | `201 {"message":"Course added successfully.","course":{...}}` |
| `GET` | `/api/registrations` | List registrations joined with student + course data | — | `200 {"registrations":[{...}]}` |
| `POST` | `/api/registrations` | Register an existing student in an existing course | `{"student_id": 1, "course_id": 2}` | `201 {"message":"Student registered successfully.","registration":{...}}` |
| `DELETE` | `/api/registrations/{id}` | Cancel (delete) a registration | — | `200 {"message":"Registration cancelled successfully.","id": 3}` |

Status codes used:

| Status | Meaning in this API |
|---|---|
| `400` | Invalid JSON, missing/invalid field, invalid foreign id format, or the course is full |
| `404` | Student/course/registration not found, or unknown API endpoint |
| `405` | Wrong HTTP method for an endpoint |
| `409` | Duplicate email/student number, duplicate course code, or the student is already registered in that course |
| `500` | Unexpected server error |
| `503` | Database temporarily unavailable |

### Student object (GET /api/students)

```json
{
  "id": 1,
  "full_name": "Amina El Idrissi",
  "email": "amina.elidrissi@student.university.edu",
  "student_number": "20243120001",
  "major": "Computer Science",
  "created_at": "2026-01-15T09:30:00Z",
  "registration_count": 1
}
```

### Course object (GET /api/courses)

```json
{
  "id": 1,
  "course_code": "CS101",
  "title": "Introduction to Programming",
  "credits": 4,
  "capacity": 30,
  "instructor": "Dr. Karim Haddad",
  "created_at": "2026-01-15T09:30:00Z",
  "registered_count": 1
}
```

### Registration object (GET /api/registrations)

```json
{
  "id": 1,
  "student_id": 1,
  "course_id": 1,
  "registered_at": "2026-01-15T09:30:01Z",
  "student_name": "Amina El Idrissi",
  "student_email": "amina.elidrissi@student.university.edu",
  "student_number": "20243120001",
  "course_code": "CS101",
  "course_title": "Introduction to Programming",
  "credits": 4,
  "capacity": 30,
  "instructor": "Dr. Karim Haddad"
}
```

### Example requests (PowerShell)

```powershell
# Health check
Invoke-RestMethod http://localhost:8083/api/health

# Add a student
$newStudentBody = @{
  full_name      = "Test Student"
  email          = "test.student@student.university.edu"
  student_number = "20243129999"
  major          = "Computer Science"
} | ConvertTo-Json
$newStudent = Invoke-RestMethod -Method Post -Uri http://localhost:8083/api/students `
  -ContentType "application/json" -Body $newStudentBody

# Add a course
$newCourseBody = @{
  course_code = "TEST101"
  title       = "Docker Fundamentals"
  credits     = 3
  capacity    = 20
  instructor  = "Dr. Test"
} | ConvertTo-Json
$newCourse = Invoke-RestMethod -Method Post -Uri http://localhost:8083/api/courses `
  -ContentType "application/json" -Body $newCourseBody

# Register the new student in the new course (ids come from the responses above)
$registrationBody = @{
  student_id = $newStudent.student.id
  course_id  = $newCourse.course.id
} | ConvertTo-Json
$newRegistration = Invoke-RestMethod -Method Post -Uri http://localhost:8083/api/registrations `
  -ContentType "application/json" -Body $registrationBody

# Cancel that registration
Invoke-RestMethod -Method Delete -Uri "http://localhost:8083/api/registrations/$($newRegistration.registration.id)"
```

The same calls with `curl` (Bash; on Windows PowerShell use `curl.exe`, because plain `curl`
is an alias for `Invoke-WebRequest`):

```bash
curl -s http://localhost:8083/api/health

curl -s -X POST http://localhost:8083/api/students \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Test Student","email":"test.student@student.university.edu","student_number":"20243129999","major":"Computer Science"}'

curl -s -X POST http://localhost:8083/api/courses \
  -H "Content-Type: application/json" \
  -d '{"course_code":"TEST101","title":"Docker Fundamentals","credits":3,"capacity":20,"instructor":"Dr. Test"}'

curl -s -X POST http://localhost:8083/api/registrations \
  -H "Content-Type: application/json" \
  -d '{"student_id":6,"course_id":5}'

curl -s -X DELETE http://localhost:8083/api/registrations/4
```

> Replace ids `6`, `5` and `4` with the ids returned by your own requests/GET calls.

### Database schema (`db/init.sql`)

| Table | Columns | Constraints |
|---|---|---|
| `students` | `id`, `full_name`, `email`, `student_number`, `major`, `created_at` | PK `id`; `email` UNIQUE; `student_number` UNIQUE |
| `courses` | `id`, `course_code`, `title`, `credits`, `capacity`, `instructor`, `created_at` | PK `id`; `course_code` UNIQUE |
| `registrations` | `id`, `student_id`, `course_id`, `registered_at` | PK `id`; UNIQUE (`student_id`, `course_id`); FKs to `students(id)` and `courses(id)` with `ON DELETE CASCADE` |

Seed data: 5 students, 4 courses (`CS101`, `MATH201`, `DB301`, `WEB210`) and 3 registrations
(`(student 1, CS101)`, `(student 2, MATH201)`, `(student 3, DB301)`).

---

## 8. Verification steps

Run these from the project folder with Docker Desktop/Engine running.

### 8.1 Build, start and inspect the containers

```powershell
docker compose up -d --build
docker compose ps
```

Expected: `course-reg-db`, `course-reg-backend` and `course-reg-frontend` are all **Up
(healthy)**; only the frontend publishes a host port (`0.0.0.0:8083->80/tcp`). The first start
takes longer because MySQL is initialising the database. If `db` is still `starting`, wait a few
seconds and run `docker compose ps` again.

```powershell
docker compose config            # resolved compose file (defaults applied)
docker compose config --services # the three services: frontend, backend, db
docker compose config --volumes  # the volume(s) declared in the Compose project
```

`docker compose config` should show the fully resolved `environment` blocks (including the
default credentials), the `app-network` network and the `mysql_data` volume.

### 8.2 Verify frontend ↔ backend ↔ database communication

1. **In the browser** open <http://localhost:8083>. The header badge should read **System online**
   (green) and the dashboard should show **5** students, **4** courses and **3** registrations.
2. **Through the frontend proxy** (this request goes browser/curl → Nginx → Flask → MySQL):

   ```powershell
   Invoke-RestMethod http://localhost:8083/api/health
   Invoke-RestMethod http://localhost:8083/api/students
   ```

   The health response should contain `"status": "ok"` and `"database": "connected"`.
3. **From inside the frontend container**, prove that Docker DNS resolves the backend service and
   that nginx's upstream is reachable:

   ```powershell
   docker compose exec frontend wget -qO- http://backend:5000/api/health
   ```

4. **From inside the backend container**, prove that it resolves the database service:

   ```powershell
   docker compose exec backend python -c "import socket; print(socket.gethostbyname('db'))"
   ```

5. **In the database container**, check the seeded rows directly. This uses the `MYSQL_*`
   variables that already exist in the `db` container, so it also works if you changed
   credentials in `.env`:

   ```powershell
   docker compose exec db sh -c 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "SELECT COUNT(*) AS students FROM students; SELECT COUNT(*) AS courses FROM courses; SELECT COUNT(*) AS registrations FROM registrations;"'
   ```

   Expected: `students = 5`, `courses = 4`, `registrations = 3`.

6. **End-to-end write test from the UI**: open the **Students** view, add a student (for example
   `Test Student` / `test.student@student.university.edu` / `20243129999` / `Computer Science`).
   A green toast confirms the API response and the new row appears immediately. Then verify the
   record was really written to MySQL:

   ```powershell
   docker compose exec db sh -c 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "SELECT id, full_name, email, student_number, major FROM students ORDER BY id;"'
   ```

   The new row should be listed. Now use **Registrations** to register that student in a course:
   the registration list joins the student's name and the course title, proving that the API
   reads from both tables. Try registering the same pair again to see the API's `409` error
   message ("This student is already registered in the selected course.") shown as a red toast.
   Use **Cancel** on a registration to delete it.
7. **Request logs** for these actions are visible in Gunicorn's access log:

   ```powershell
   docker compose logs backend --tail=30
   ```

   You should see lines such as `"POST /api/students HTTP/1.1" 201` and
   `"DELETE /api/registrations/4 HTTP/1.1" 200`. Nginx access logs can be checked with
   `docker compose logs frontend --tail=30`.

### 8.3 Stop, restart and verify data persistence

The records are stored in the named volume `course_registration_mysql_data`, not inside the
container.

1. Add a clearly identifiable record from the UI (or API), for example a student named
   **"Persistence Check"** with student number `20243128888`, and note the student count.
2. Stop and restart the containers:

   ```powershell
   docker compose stop
   docker compose ps -a          # all three containers are "Exited"
   docker compose start
   docker compose ps             # wait for all three to be "healthy" again
   ```

   Refresh <http://localhost:8083>: the **Persistence Check** student is still listed and the
   count is unchanged.

3. Now test a full application restart (containers and network are removed, the volume is kept):

   ```powershell
   docker compose down
   docker compose ps -a          # no course-reg-* containers remain
   docker volume ls              # course_registration_mysql_data is still listed
   docker compose up -d          # no --build needed; MySQL reuses the volume
   docker compose ps             # wait for all three to be "healthy"
   ```

   Refresh the browser and re-run the database query from step 8.2.5: the record is still there.
   `db/init.sql` is **not** executed again because the data directory is not empty.

4. Inspect the volume and its mount:

   ```powershell
   docker volume ls
   docker volume inspect course_registration_mysql_data
   docker inspect course-reg-db --format "{{json .Mounts}}"
   ```

   The last command shows the mount with `"Destination": "/var/lib/mysql"` and the volume name.

> **Data-loss warning:** `docker compose down -v` (or `docker volume rm
> course_registration_mysql_data`) deletes the data volume. Only use it when you deliberately want
> a fresh database; the next `docker compose up -d --build` will re-run `db/init.sql` and reseed
> the original sample data. Plain `docker compose down` never deletes the volume.

### 8.4 View logs and inspect running containers

```powershell
docker compose ps                       # status, health, ports
docker compose logs --tail=50           # logs from all services
docker compose logs --tail=30 db        # MySQL init/startup logs
docker compose logs --tail=20 frontend  # nginx access/error logs
docker compose logs -f backend          # follow API logs (Ctrl+C to stop)
docker compose top                      # processes running in each container
docker stats --no-stream                # CPU / memory snapshot
docker inspect course-reg-backend       # full container config, networks, mounts
docker inspect course-reg-db
```

Useful targeted inspections:

```powershell
docker inspect course-reg-backend --format "{{json .NetworkSettings.Networks}}"
docker inspect course-reg-backend --format "{{.State.Health.Status}}"
docker inspect course-reg-db --format "{{json .Mounts}}"
```

### 8.5 Verify networking and DNS

```powershell
docker network ls
docker network inspect app-network
docker inspect course-reg-frontend --format "{{json .NetworkSettings.Networks}}"
```

Expected:

- `docker network ls` lists **`app-network`** with driver `bridge`.
- `docker network inspect app-network` lists `course-reg-db`, `course-reg-backend` and
  `course-reg-frontend` under **Containers**, each with an IP address in the same subnet.
- The backend can reach the database by service name `db`, and the frontend can reach the backend
  by service name `backend` (steps 8.2.3 and 8.2.4).

```powershell
docker compose exec backend python -c "import socket; print(socket.gethostbyname('db')); print(socket.gethostbyname('backend'))"
docker compose exec frontend wget -qO- http://backend:5000/api/health
docker compose exec backend python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:5000/api/health').read().decode())"
```

The backend is intentionally not published on a host port; it is reached through the frontend
proxy or from inside the network. This demonstrates container-to-container communication rather
than host access.

---

## 9. Screenshots

The screenshots were captured from the running stack on 16 December 2026. During testing,
Maya Chen (student 6) and the course AI310 were added, and Maya was registered in AI310.
The dashboard therefore shows **6 students, 5 courses and 4 registrations**; the seed data
started with 5 students, 4 courses and 3 registrations. The terminal-style images show the
actual captured command output.

### 1. Dashboard

![Dashboard](screenshots/01-dashboard.png)

### 2. Students view

![Students view](screenshots/02-students.png)

### 3. Courses view

![Courses view](screenshots/03-courses.png)

### 4. Registrations view

![Registrations view](screenshots/04-registrations.png)

### 5. Docker Compose services and health

![Docker Compose services](screenshots/05-docker-compose-ps.png)

### 6. Container logs

![Container logs](screenshots/06-docker-compose-logs.png)

### 7. Docker network inspection

![Docker network inspection](screenshots/07-network-inspect.png)

### 8. Data persistence after restart

![Data persistence after restart](screenshots/08-persistence-after-restart.png)

### 9. Dashboard after restarting the whole stack

![Dashboard after restart](screenshots/09-persistence-dashboard.png)

### 10. API tests through the Nginx frontend

![API tests](screenshots/10-api-tests.png)

---

## 10. Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `Bind for 0.0.0.0:8083 failed: port is already allocated` | Another process (or a previous run) uses port 8083 | Set `FRONTEND_PORT=8090` (or another free port) in `.env`, then `docker compose up -d`. If a previous stack of this project is still running, use `docker compose down` first. |
| `db` stays `starting` / `unhealthy`, backend waits | First MySQL initialisation can take 30–90 s; or not enough memory/disk | Wait and run `docker compose ps` again. Check `docker compose logs db`. Make sure Docker Desktop has at least ~2 GB RAM available. |
| `backend` is unhealthy / restarting | Wrong DB credentials (e.g. `.env` changed after the volume was created), missing env vars, or DB not reachable | `docker compose logs backend`; see the next two rows. |
| `Access denied for user 'course_user'@'...'` | The MySQL volume was initialised with different credentials than the current `.env` | Restore the old values, or reset the volume with `docker compose down -v` and `docker compose up -d --build` (**this deletes all records**). |
| `Missing required environment variable DB_...` in backend logs | The backend was started without the environment that compose provides (e.g. running `python app.py` directly) | Use `docker compose up -d --build`, or export `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` before running the API outside Docker. |
| `502 Bad Gateway` when calling `/api/...` | Backend container is not healthy yet | `docker compose ps` and `docker compose logs backend`; wait for `(healthy)`. |
| API returns `502` after the backend was recreated alone | Nginx resolved the `backend` service name at startup and cached the old container IP | `docker compose restart frontend` (or `docker compose up -d --force-recreate frontend`) so Nginx resolves the new IP. A full `docker compose down` / `up` avoids this. |
| Browser still shows an old page/script after rebuilding | Static files may be cached by the browser | Hard refresh (`Ctrl+Shift+R` / `Ctrl+F5`), or restart the frontend container. |
| Changes to `db/init.sql` are not applied | MySQL only runs files in `/docker-entrypoint-initdb.d` when the data directory is empty | For a disposable/demo database: `docker compose down -v` then `docker compose up -d --build` (**deletes data**). Otherwise apply the SQL manually with `docker compose exec -T db ...` or keep the existing schema. |
| `page not found` / HTML returned for `/api/...` | Nginx only proxies `/api/` (with trailing slash); `/api` without a slash is handled by the SPA fallback | Use the documented endpoints (always `/api/...`). Direct API testing can also use `http://localhost:8083/api/health`. |
| `Using a password on the command line interface can be insecure` | Harmless MySQL client warning when using `-p` in the verification commands | No action needed (or use `docker compose exec db mysql ...` interactively). |
| `curl: command not found` / `curl` behaves differently | On PowerShell, `curl` is an alias for `Invoke-WebRequest` | Use `curl.exe` on Windows, or `Invoke-RestMethod` as shown in section 7. |
| `Cannot connect to the Docker daemon` | Docker Desktop/Engine is not running | Start Docker Desktop (Windows/macOS) or the Docker service (Linux), then retry `docker compose up -d --build`. |
| `exec format error` / image platform warnings | Building/running an image for a different CPU architecture | Use images with multi-arch support (all images here are multi-arch) and avoid forcing `platform:` unless needed. |

Useful diagnostic bundle:

```powershell
docker compose ps -a
docker compose logs --tail=100
docker compose config
docker network inspect app-network
docker volume ls
```

---

## 11. Implementation notes and assumptions

- **No local `.env` is required.** The defaults in `docker-compose.yml` use `${VAR:-default}`
  syntax, so a fresh clone runs with `docker compose up -d --build`.
- **Credentials in code:** `backend/app.py` reads `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` and
  `DB_PASSWORD` from environment variables and has no hard-coded credentials. Compose supplies
  them from its defaults or from `.env`.
- **Backend port exposure:** the backend listens on port 5000 inside the network only
  (`expose: "5000"`); the host reaches it through the Nginx proxy at `/api/`. This keeps the API
  and database off host ports while still allowing container-to-container communication by
  service name.
- **Capacity enforcement:** `POST /api/registrations` locks the course row (`SELECT ... FOR
  UPDATE`) before checking `COUNT(*)` and inserting, so two simultaneous requests cannot both
  take the last seat. The `UNIQUE (student_id, course_id)` constraint is a second line of defence
  against duplicate registrations.
- **Seed data:** `db/init.sql` inserts 5 students, 4 courses and 3 registrations (explicit ids
  1–5 and 1–4). These sample records are created once, on first database initialisation. The
  `CREATE TABLE IF NOT EXISTS` statements and seed inserts are not idempotent against an existing
  manually-modified database, which matches the MySQL init-script model.
- **Timestamps:** `created_at` / `registered_at` are MySQL `TIMESTAMP` columns; the backend uses
  a UTC session (`SET time_zone = '+00:00'`) and serialises them as ISO-8601 strings ending in
  `Z`. The browser formats them in the visitor's locale.
- **Frontend routing:** plain hash-based view switching (`#dashboard`, `#students`, `#courses`,
  `#registrations`) inside a single `index.html`, with no client-side framework. Nginx still has
  an SPA-friendly `try_files ... /index.html` fallback for deeper paths.
- **No CORS configuration is needed** because the browser only talks to its own origin
  (`http://localhost:8083`); nginx performs the cross-container call server-side.
- **MySQL 8 authentication:** `cryptography` is included in `requirements.txt` because PyMySQL
  needs it for MySQL 8's default `caching_sha2_password` plugin on a non-TLS connection.
- **Default credentials are for the homework demo only.** They are intentionally simple and
  visible in `.env.example`/`docker-compose.yml`; do not reuse them for anything public. For a
  real deployment, provide a `.env` with strong secrets and do not commit it (`.gitignore`
  already ignores `.env`).
