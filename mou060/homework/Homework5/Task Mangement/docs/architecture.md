# TaskFlow architecture

TaskFlow is one web application split into three containers. It is not a set of microservices. There is no cache, queue, or extra database.

## Request path

```text
Browser
  → http://localhost:8080
  → frontend container (Nginx on port 80)
       static files for the Vue app
       /api/... proxied to backend:8000, prefix kept
  → backend container (Uvicorn on port 8000)
  → db container (PostgreSQL 16 on port 5432)
  → named volume postgres_data
```

The Compose project name is `taskflow`. The shared network is `app-network`. Only the frontend publishes a host port (`8080:80`). The database hostname inside the network is `db`.

Nginx resolves `backend` at request time and proxies with the `/api` prefix intact, so a browser call to `/api/health` reaches the FastAPI route `/api/health`.

## Startup

The backend entrypoint:

1. Validates required environment variables and refuses to start when a secret is missing or too short. It logs field names, not secret values.
2. Waits until PostgreSQL accepts a connection.
3. Runs `alembic upgrade head`.
4. Seeds the administrator when `ADMIN_EMAIL` is not already present.
5. Starts Uvicorn.

`GET /api/health` only checks that the process is serving. `GET /api/health/ready` also runs `SELECT 1`.

## Data

Both tables use UUID primary keys and timezone-aware timestamps. Status, priority, and role are stored as strings with check constraints, not as PostgreSQL enum types.

`users` stores the display name, a unique lowercase email, an Argon2 password hash, the role (`user` or `admin`), and whether the account is active.

`tasks` belong to one user. The foreign key does not cascade deletes. The application does not offer a user-deletion endpoint. A task has a title, an optional description, a status (`todo`, `in_progress`, `completed`), a priority (`low`, `medium`, `high`), and an optional due date.

Indexes cover email, task owner, task status, and due date.

## Authentication and authorization

Registration always creates `role=user`. A request that tries to send `role=admin` is rejected. Passwords need 8 to 128 characters, including one letter and one number. The seeded administrator password is only checked for length, because it is an operator secret rather than a registration form.

Login compares the password with Argon2. Unknown email, wrong password, and inactive account return the same 401 body: `Invalid email or password.` Missing accounts still run a hash comparison so the response time is closer to a real check.

A successful login returns an HS256 JWT. The token subject is the user id. The token does not include the role. Each protected request loads the user from the database, so a deactivated account loses access immediately.

Task queries always filter by the signed-in user. Another account's task id returns 404. Administrator routes check the database role and return 403 for anyone else. An administrator cannot change the active flag on their own account.

The browser stores the token in `sessionStorage`. That is readable by scripts on this origin. An HttpOnly cookie would hide it from those scripts and would need CSRF protection on writes. The interface uses the role only to choose a page. The API does not trust that choice.

## Frontend

Vue Router pages:

- `/` public landing page
- `/login` and `/register` for guests
- `/app`, `/app/tasks`, and `/app/profile` for a signed-in user
- `/admin`, `/admin/users`, `/admin/analytics`, and `/admin/profile` for an administrator. Analytics is aggregate counts. There is no page that lists every account's tasks.

A full page load calls `GET /api/auth/me` when a token is present. Logout removes the token. The theme is chosen from `localStorage` or, when that is empty, from the system color scheme, and an inline script sets it before the first paint.

## Production and development

`docker-compose.yml` is the production-style stack. Images contain the built frontend and the backend code. Nothing is bind-mounted, and Uvicorn does not reload.

`docker-compose.dev.yml` is an optional overlay. It bind-mounts `./backend` and `./frontend`, runs Uvicorn with `--reload`, and serves the frontend with the Vite development server on port 8080 so edits show up without a new image. The database service and the `postgres_data` volume are shared with the production file. Details and commands are in the README.
