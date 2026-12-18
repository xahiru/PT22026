# SmartLib backend

Spring Boot 3.5 (Java 21) REST API for SmartLib: JWT authentication, book catalogue, borrowing and returns, admin dashboard, and genre prediction through the Python ML service.

- API reference: [docs/API.md](docs/API.md)
- Database schema: [docs/database-schema.md](docs/database-schema.md)
- Task guide: [smartlib-backend-task-guide.md](smartlib-backend-task-guide.md)

## Layout

```text
src/main/java/com/smartlib/
  config/      security, CORS, properties, bootstrap admin, clock
  security/    JWT service and filter, user principal, JSON 401/403
  controller/  REST endpoints (auth, books, loans, dashboard, users)
  service/     business logic and transactions
  repository/  Spring Data JPA repositories and search specifications
  entity/      User, Book, Loan, Role, LoanStatus
  dto/         request and response records
  client/      HTTP client for the ML service
  exception/   ApiError and @RestControllerAdvice
  validation/  ISBN validator
```

## Build and test

Maven doesn't need to be installed: the wrapper downloads it.

```powershell
.\mvnw.cmd test
```

```powershell
.\mvnw.cmd package
```

The tests use H2 in PostgreSQL mode. `PostgresIntegrationTest` runs the main flows on a real PostgreSQL 16 through Testcontainers. It is **skipped automatically when Docker isn't running**, so start Docker Desktop to include it.

## Run locally

You need a PostgreSQL database `library_db` on `localhost:5432`. Copy `.env.example` to `.env`, then set at least the database password, `JWT_SECRET`, and `ADMIN_EMAIL`/`ADMIN_PASSWORD`.

```powershell
.\mvnw.cmd spring-boot:run
```

Public registration always creates USER accounts. The first ADMIN is created at startup from `ADMIN_EMAIL` and `ADMIN_PASSWORD`; this is skipped when they are empty or the email already exists.

## Configuration

Every setting is an environment variable; see [.env.example](.env.example).

| Variable | Default | Notes |
|---|---|---|
| `SPRING_DATASOURCE_URL` | `jdbc:postgresql://localhost:5432/library_db` | in Compose use host `db` |
| `SPRING_DATASOURCE_USERNAME` / `_PASSWORD` | `postgres` / `password` | override in every real deployment |
| `SPRING_JPA_HIBERNATE_DDL_AUTO` | `update` | use `validate` once migrations exist |
| `JWT_SECRET` | dev-only value | base64, at least 32 bytes; **must** be overridden |
| `JWT_EXPIRATION` | `PT24H` | ISO-8601 duration |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:3000` | not needed behind the nginx proxy |
| `LOAN_DURATION` | `P14D` | loan period |
| `ADMIN_EMAIL` / `ADMIN_PASSWORD` / `ADMIN_NAME` | empty | bootstrap administrator |
| `ML_SERVICE_URL` | `http://localhost:8000` | in Compose: `http://ml-service:8000` |
| `ML_CONNECT_TIMEOUT` / `ML_READ_TIMEOUT` | `PT1S` / `PT3S` | as proposed in `ml/README.md` |

## Docker

```powershell
docker build -t smartlib-backend .
```

The image builds with Maven, runs as a non-root user on port **8080**, and has a `HEALTHCHECK` on `/actuator/health`.

For the group leader's `docker-compose.yml`, the backend needs:

- service name `backend`, which frontend/nginx.conf proxies `/api/` to;
- build context `./backend`, port 8080;
- `SPRING_DATASOURCE_URL=jdbc:postgresql://db:5432/library_db` plus the database credentials;
- `ML_SERVICE_URL=http://ml-service:8000`;
- `JWT_SECRET`, `ADMIN_EMAIL` and `ADMIN_PASSWORD` from the root `.env`;
- `depends_on`: `db` (condition `service_healthy`). It does **not** need `ml-service` to be healthy, because prediction failures return 503 and the rest of the API keeps working.
