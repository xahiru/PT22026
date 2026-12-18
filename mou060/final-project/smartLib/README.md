# SmartLib

SmartLib is an intelligent library management system with a React web frontend, a Spring Boot REST API, a Python genre-prediction service, and PostgreSQL storage. Docker Compose builds and runs the services together.

## Architecture

```mermaid
flowchart LR
    Browser -->|HTTP :3000| Frontend["Nginx + React"]
    Frontend -->|/api/v1| Backend["Spring Boot :8080"]
    Backend -->|JDBC| Database[("PostgreSQL 16")]
    Backend -->|HTTP :8000| ML["FastAPI + trained model"]
```

The browser uses same-origin `/api/v1` requests. Nginx forwards those requests to `backend` on the private Compose network; Docker hostnames are not embedded in browser JavaScript. PostgreSQL and the ML service are also private to that network.

## Technology and layout

- **Frontend:** React 18, TypeScript, Vite, Nginx
- **Backend:** Java 21, Spring Boot 3.5, Spring Data JPA, Spring Security
- **Genre prediction:** Python 3.12, FastAPI, scikit-learn, Joblib
- **Database:** PostgreSQL 16

```text
.
├── backend/       Spring Boot API and Dockerfile
├── frontend/      React client, Nginx config, and Dockerfile
├── ml/            FastAPI app, trained model, and Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Prerequisites

- Docker Desktop (or Docker Engine with the Compose plugin)
- Enough disk space for the Java, Node, Python/ML, and PostgreSQL images

No host Java, Node.js, Python, or PostgreSQL installation is needed to run the Compose deployment.

## Configure and start

Create a local environment file and replace the sample passwords and JWT secret:

```powershell
Copy-Item .env.example .env
```

Set `JWT_SECRET` to a random base64-encoded value of at least 32 bytes (for example, generate one with `openssl rand -base64 48`). `POSTGRES_PASSWORD` is required. The optional `ADMIN_EMAIL` and `ADMIN_PASSWORD` create the initial administrator only when that email does not already exist. Change the sample admin password before starting; public registration creates regular users only.

Build and start all services:

```powershell
docker compose up --build -d
```

Check readiness and logs:

```powershell
docker compose ps
docker compose logs -f
docker compose logs -f backend
```

Stop the containers:

```powershell
docker compose down
```

Rebuild after code changes:

```powershell
docker compose up --build -d
```

`docker compose down` preserves the named PostgreSQL volume. **`docker compose down -v` permanently deletes that volume and all database data.**

## Services and API

| Service | Address | Notes |
|---|---|---|
| Frontend | `http://localhost:3000` | Host port can be changed with `FRONTEND_PORT` |
| Backend API | `http://localhost:3000/api/v1` | Routed by frontend Nginx; backend port 8080 is internal |
| ML health | Internal `http://ml-service:8000/health` | Not published on the host |
| PostgreSQL | Internal `db:5432` | Not published on the host |

The API includes authentication, books, loans, users, dashboard, and admin operations. Use the actual API contract in [backend/docs/API.md](backend/docs/API.md). The backend health check is available in `docker compose ps` and Docker health status. Genre prediction is `POST /api/v1/books/predict-genre`; it requires an administrator token and the running ML service. The real trained model is packaged from `ml/models/book_genre_model.joblib`.

## Environment configuration

Compose reads variables from the root `.env` file. See [.env.example](.env.example) for the full setup. Database credentials are shared between the PostgreSQL container and Spring Boot; the backend connects to `jdbc:postgresql://db:5432/<POSTGRES_DB>`. `ML_SERVICE_URL` defaults to `http://ml-service:8000`.

Do not put secrets in frontend build variables. The production frontend uses the relative API base `/api/v1`; its Nginx configuration proxies the `/api/` path to the backend container.

## Persistence

PostgreSQL stores its data in the named Compose volume `postgres-data`. Container restarts and `docker compose down` preserve the volume. Back up or deliberately remove it only when appropriate; `docker compose down -v` removes the database contents.

## Troubleshooting

- **Compose reports a missing variable:** copy `.env.example` to `.env`; set a non-empty `POSTGRES_PASSWORD` and a valid base64 `JWT_SECRET`.
- **Frontend is not ready:** inspect `docker compose logs frontend backend`; the frontend waits for the backend health check.
- **Backend cannot connect to PostgreSQL:** check `docker compose ps` and `docker compose logs db backend`. Compose waits for `db` to pass `pg_isready` before starting the backend.
- **Genre prediction is unavailable:** check `docker compose logs ml-service backend`. The ML health endpoint reports model readiness; restore the real model artifact if it is missing or incompatible.
- **Host port 3000 is occupied:** set another `FRONTEND_PORT` in `.env`, then recreate the frontend container.
- **Resetting local database data:** `docker compose down -v` deletes the persistent database volume. Do not use it when the data must be retained.

## Development checks

The frontend scripts are in [frontend/package.json](frontend/package.json); run its `build`, `test`, and `lint` scripts from `frontend/`. The backend Maven wrapper is `backend/mvnw.cmd`; the ML tests and model instructions are documented in [ml/README.md](ml/README.md).
