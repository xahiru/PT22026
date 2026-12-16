# Demo checklist

Start from the repository root with a configured `.env`. Replace the sample secrets before showing this to anyone outside the local machine.

## Start

- [ ] `docker compose up --build -d`
- [ ] `docker compose ps` shows `db`, `backend`, and `frontend` healthy
- [ ] `docker compose logs backend` includes `migrations applied` and either `admin seed created` or `admin seed skipped`
- [ ] `curl http://localhost:8080/api/health` returns `{"status":"ok"}`
- [ ] `curl http://localhost:8080/api/health/ready` returns `{"status":"ok","database":"ok"}`
- [ ] `docker compose exec backend python -c "import socket; print(socket.gethostbyname('db'))"` prints an address

## Public pages

- [ ] `docker compose exec backend python scripts/seed_demo_data.py` loads 100 demo users and 500 tasks
- [ ] `http://localhost:8080/` shows the landing page, with links to register and sign in
- [ ] The sun/moon control switches theme, and a refresh keeps that choice
- [ ] Register a new account. It opens the user overview
- [ ] Refresh the overview. The same account is still signed in
- [ ] Log out. The login page is shown and a refresh stays logged out
- [ ] Sign in with a wrong password. The message is `Invalid email or password.`

## Tasks

- [ ] Create a task with a title, priority, status, and due date
- [ ] The overview counts include that task
- [ ] Edit the task from My tasks
- [ ] Filter by a status that does not match. The page says there are no matching tasks
- [ ] Search for part of the title and find the task
- [ ] Delete a task and confirm it leaves the list

## Administrator

- [ ] Sign in as the seeded administrator (`ADMIN_EMAIL` / `ADMIN_PASSWORD` from `.env`)
- [ ] The admin overview shows user and task counts
- [ ] Users lists accounts and does not show a password hash
- [ ] The current administrator row cannot be deactivated
- [ ] Deactivate the demo user. That user can no longer sign in, with the same invalid-login message
- [ ] Activate the demo user again and confirm they can sign in
- [ ] Analytics shows status and priority charts and does not list task titles or owners
- [ ] Profile updates the signed-in name, and a password change requires the current password
- [ ] While signed in as the normal user, open `http://localhost:8080/admin`. The app returns to `/app` and says access was denied

## Persistence

Do not use `docker compose down -v` here. The `-v` flag deletes the database volume.

- [ ] Note a task title
- [ ] `docker compose down`
- [ ] `docker compose up -d`
- [ ] Sign in again and confirm that task is still there

## Tests

- [ ] `docker compose exec backend pytest` passes

## Stop

- [ ] `docker compose down`
