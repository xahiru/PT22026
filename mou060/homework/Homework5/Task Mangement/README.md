# TaskFlow

TaskFlow is a small task-management application for one course demonstration. People register, keep their own tasks, and an administrator can review accounts and tasks. The browser, API, and database run as three containers started by one Docker Compose file.

## Architecture

The browser talks only to the frontend at `http://localhost:8080`. Nginx serves the Vue application and proxies every `/api/` request to the backend, keeping the `/api` prefix. The backend connects to PostgreSQL using the hostname `db`. The database port is not published on the host.

```text
Browser
  → localhost:8080
  → frontend (Nginx)
  → backend:8000
  → db:5432
  → named volume postgres_data
```

All three services share the bridge network `app-network`. More detail is in [docs/architecture.md](docs/architecture.md). A click-through demo is in [docs/demo-checklist.md](docs/demo-checklist.md).

## Stack

- Frontend: Vue 3, Vue Router, Vite, served by Nginx
- Backend: Python 3.12, FastAPI, SQLAlchemy, Alembic, Argon2, PyJWT
- Database: PostgreSQL 16
- Orchestration: Docker Compose

## Repository structure

```text
frontend/              Vue application, Nginx config, and frontend image
backend/data/          Demo CSV files: 100 users and 500 tasks
backend/scripts/       Script that inserts those rows
docs/                  Architecture notes and the demo checklist
docker-compose.yml     Production-style stack
docker-compose.dev.yml Optional live-reload overlay
.env.example
```

## Prerequisites

On the machine that will run TaskFlow:

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) on Windows or macOS, or Docker Engine plus the Compose plugin on Linux.
2. Confirm the tools respond:

```bash
docker --version
docker compose version
```

3. Copy this project onto that machine (clone the repository, or copy the folder). The commands below are run from the project root, the folder that contains `docker-compose.yml`.

Git and Node.js are not required for the production stack. Docker builds the frontend and backend inside images.

## Set up on a new machine

### 1. Create the environment file

```bash
cp .env.example .env
```

On Windows PowerShell, the same step is `Copy-Item .env.example .env`.

Open `.env` and replace `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, and `ADMIN_PASSWORD`. Keep `DATABASE_URL` in sync with the database name, user, and password. The host in that URL must stay `db`. If a password contains characters such as `@`, `:`, `/`, or `#`, URL-encode that password inside `DATABASE_URL`.

The application reads secrets from the environment. Source code does not contain a JWT signing key or a database password.

| Variable | Purpose |
| --- | --- |
| `POSTGRES_DB` | Database name created by the Postgres image |
| `POSTGRES_USER` | Database user |
| `POSTGRES_PASSWORD` | Database password. Applied when the volume is first created |
| `DATABASE_URL` | SQLAlchemy URL. The host must be `db`, not `localhost` |
| `JWT_SECRET_KEY` | HMAC secret for access tokens. At least 16 characters |
| `JWT_ALGORITHM` | Must be `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime, from 1 to 1440. Default in the example file is 60 |
| `ADMIN_EMAIL` | Email of the seeded administrator |
| `ADMIN_PASSWORD` | Password of the seeded administrator. At least 8 characters |
| `APP_ENV` | Label written to the startup log, such as `development` |

Run later Compose commands from this same directory so Compose reads `.env`. If a command says a variable is required, add `--env-file .env`.

### 2. Choose how to start

Use one of these commands. Both read the same `.env`, database volume, and network. They differ in how the frontend and backend run.

**Development mode.** Use this while changing frontend or backend code. Saving a file updates the running app. An ordinary source change does not need a new image.

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up
```

- Edit frontend or backend code.
- Changes are detected automatically.
- No image rebuild is needed for ordinary source-code changes.

**Production mode.** Use this to run the finished app, or to hand the project to someone who will only open it in the browser. The images contain the built site and the API. A code change is picked up only after the images are built again.

```bash
docker compose up -d --build
```

- Uses the production images.
- No development source mounts.
- Rebuild when application code changes.

Add `--build` to the development command the first time, so Docker creates the images before the file watcher starts. Later development starts can omit it. The first build downloads images and installs dependencies. Later starts are faster.

On startup the backend waits for PostgreSQL, applies Alembic migrations, and seeds the administrator once. The log lines `migrations applied` and `admin seed created` mean that first start succeeded. A later start logs `admin seed skipped` when that email already exists. Seeding does not change an existing account's role or password.

Check that all three containers are healthy:

```bash
docker compose ps
```

Open `http://localhost:8080`.

### 3. Load the demo users and tasks

The files `backend/data/users.csv` (100 accounts) and `backend/data/tasks.csv` (500 tasks) are included in the project. Every demo email ends in `@gmail.com`. The password for each account is that person's last name plus `2026`.

Example: Amina Haddad, `amina.haddad@gmail.com`, password `Haddad2026`.

Insert them after the stack is up:

```bash
docker compose exec backend python scripts/seed_demo_data.py
```

The script hashes each password with Argon2 before storing it. Running it again skips emails and task titles that are already present, so it does not create duplicates and does not reset passwords. It does refresh when those demo accounts and their tasks were created, spreading them across the last 14 days so the analytics charts are not all on one day. These accounts are normal users. The administrator still comes from `ADMIN_EMAIL` and `ADMIN_PASSWORD`.

Sign in as `amina.haddad@gmail.com` / `Haddad2026` and open My tasks. Sign in as the administrator and open Users to page through the accounts, or Analytics for counts only.

To rebuild the CSV files from the name lists, run `python scripts/generate_demo_data.py` on the host from the `backend` directory, then run the insert command again. Regeneration does not update accounts that were already inserted.

## Accounts

Register from **Get started** on the public page. A new account is always a normal user. Registration cannot choose the administrator role.

The administrator is created from `ADMIN_EMAIL` and `ADMIN_PASSWORD`. With the sample `.env.example` values that account is `admin@example.com` / `change_this_admin_password`. Change those values before any use outside this demo. If someone registers that email before the first seed, the seed skips and that account stays a normal user.

Sign in at `http://localhost:8080/login`.

- A normal user lands on `/app`.
- An administrator lands on `/admin`.
- A wrong email, a wrong password, and a deactivated account all return the same message: `Invalid email or password.`

The access token is stored in `sessionStorage` under `taskflow.token`. It is cleared when the tab closes and when the user logs out. It is not an HttpOnly cookie, so a script running on this origin could read it. An HttpOnly cookie would hide the token from page scripts, and it would need extra CSRF protection on state-changing requests. This demo uses the header token so the frontend and API stay simple. The browser role is only a display hint. Every protected request loads the account from the database again.

## Using the application

- **Overview** shows counts and the latest tasks, and can create a task.
- **My tasks** searches by title, filters by status and priority, and edits or deletes only that account's tasks. The list is paged, 10 at a time, up to 50.
- Status values are To do, In progress, and Completed. Priorities are Low, Medium, and High.
- **Profile** lets a signed-in person update their full name, or change their password after entering the current one.
- **Admin overview**, **Users**, and **Analytics** are available only to an administrator. A normal user who opens `/admin` returns to `/app` with a short access message. Analytics shows counts, donuts, and bars. It does not list another account's tasks.
- An administrator can activate or deactivate another account. The current account cannot change its own status. Deactivated accounts cannot sign in. Password hashes are never returned.

The theme follows the operating system until someone uses the sun/moon control. That choice is stored in `localStorage` as `taskflow-theme` and is applied before the page paints. Pages respect reduced-motion preferences.

## API

Interactive docs: `http://localhost:8080/api/docs`. The OpenAPI document is `/api/openapi.json`.

| Method | Path | Who |
| --- | --- | --- |
| GET | `/api/health` | Public. Process check only: `{"status":"ok"}` |
| GET | `/api/health/ready` | Public. Process plus `SELECT 1` |
| POST | `/api/auth/register` | Public |
| POST | `/api/auth/login` | Public |
| GET | `/api/auth/me` | Signed in |
| PATCH | `/api/auth/profile` | Signed in. Full name |
| POST | `/api/auth/password` | Signed in. Current password required |
| GET, POST | `/api/tasks` | Signed in. Own tasks |
| GET | `/api/tasks/summary` | Signed in |
| GET, PATCH, DELETE | `/api/tasks/{id}` | Signed in. Another account's id is `404` |
| GET | `/api/admin/summary` | Administrator |
| GET | `/api/admin/users` | Administrator |
| PATCH | `/api/admin/users/{id}/status` | Administrator |
| GET | `/api/admin/analytics` | Administrator. Counts only |

Example:

```bash
curl http://localhost:8080/api/health
curl http://localhost:8080/api/health/ready
```

## Tests

From the repository root, after the stack is running:

```bash
docker compose exec backend pytest
```

Tests use a separate database named `taskflow_test` on the same Postgres server. They do not truncate the `taskflow` database used by the UI.

## Operations

```bash
docker compose ps
docker ps
docker compose logs
docker compose logs -f frontend
docker compose logs -f backend
docker compose logs -f db
```

Container names follow the Compose project name `taskflow`, for example `taskflow-backend-1`. If a name does not match, use `docker compose ps` and then `docker inspect <container-name>`.

```bash
docker inspect taskflow-backend-1
docker compose exec backend sh
docker compose exec db psql -U taskflow_user -d taskflow
```

If the `psql` user or database differs from the sample file, use the values in `.env`.

Confirm the backend can resolve the database service without printing the connection string:

```bash
docker compose exec backend python -c "import socket; print(socket.gethostbyname('db'))"
docker compose exec backend python -c "import os; print('DATABASE_URL configured:', bool(os.getenv('DATABASE_URL')))"
```

## Persistence

PostgreSQL data is stored in the named volume `postgres_data`.

1. Register a user and create a task. Note the title.
2. Stop the containers without deleting volumes:

```bash
docker compose down
```

3. Start again:

```bash
docker compose up -d
```

4. Sign in and confirm the task is still listed.

`docker compose down` keeps `postgres_data`. `docker compose down -v` deletes named volumes, including every user and task. Do not use `-v` when you are demonstrating persistence.

Changing `POSTGRES_PASSWORD` in `.env` does not change the password inside an existing volume. After a password change, either point `DATABASE_URL` at the original password or remove the volume with `docker compose down -v` and start again. Removing the volume deletes the data.

## Development with live reload

`docker compose up` builds production images. The frontend image is Nginx serving a built site, and the backend image runs Uvicorn without a reloader. Editing a file on the host does not change those containers until the next image build.

For day-to-day coding, start the development stack instead. `docker-compose.dev.yml` is merged on top of the production file. It does not replace that file.

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

What this changes:

- `./backend` is bind-mounted into the backend container. `UVICORN_RELOAD=1` makes Uvicorn restart when Python files change. On Docker Desktop, file watching uses polling so Windows and macOS bind mounts are picked up.
- `./frontend` is bind-mounted into a Vite development server, with a separate volume for `node_modules`. The browser stays at `http://localhost:8080`. Vite proxies `/api` to the backend container and enables hot module replacement. Saving a Vue file updates the open page without rebuilding the image.
- The database service, network, and `postgres_data` volume are the same ones the production file uses.

The first development start installs frontend packages into the `frontend_node_modules` volume. The next start reuses them.

These edits still need a container rebuild or restart:

- Python dependency changes in `backend/requirements.txt`: build the backend image again.
- Frontend dependency changes in `frontend/package.json`: run `npm install` in the frontend container, or remove the Compose volume `taskflow_frontend_node_modules`, then start again.
- Database model changes: restart the backend so the entrypoint can run Alembic. A reload from a saved Python file does not re-run migrations.

Return to the production-style containers with:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml down
docker compose up --build -d
```

`down` without `-v` keeps `postgres_data`. Add `-v` only when you also intend to delete the database and the frontend `node_modules` volume.

## Stop

```bash
docker compose down
```

## Troubleshooting

- **Backend exits immediately.** Read `docker compose logs backend`. The usual cause is a missing or too-short value in `.env`. The log names the field and does not print the secret.
- **Backend stays unhealthy.** Wait for the database health check, then read the backend log for a migration or seed error.
- **The page cannot reach the API.** Wait until `docker compose ps` shows the backend as healthy. Nginx proxies `/api/` to `http://backend:8000` and keeps the `/api` prefix.
- **Port 8080 is already in use.** Stop the other process, or change the host port in `docker-compose.yml`.
- **Login says the email or password is invalid for the administrator.** Confirm `ADMIN_EMAIL` and `ADMIN_PASSWORD` match the account that was seeded on the first start. A later change to `ADMIN_PASSWORD` does not reset an existing account.
- **Password changes are ignored.** See Persistence. Database credentials are applied when the volume is first created.

## Security notes and limitations

- Sample values in `.env.example` are placeholders. Replace them in `.env` before any use outside a local demo. `.env` is gitignored.
- `backend/data/users.csv` lists demo passwords in plain text (last name plus `2026`). They are fake accounts for this project, not accounts to reuse anywhere else.
- PostgreSQL is not exposed on the host.
- `/api/health` does not report configuration. A failed readiness check returns only that the database is unavailable.
- Passwords are hashed with Argon2. Access tokens are HS256 JWTs and do not carry the role. The role is read from the database on each request, so deactivation takes effect immediately.
- There is no profile editor, password reset, or account deletion. Administrators cannot edit or delete tasks. There is no email delivery, file upload, or background queue.
