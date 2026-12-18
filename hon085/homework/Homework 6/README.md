# Homework 6 · Daymark

Daymark is a task board for a portfolio launch. Add a task, set its priority and due date, and move it from **To do** through **In progress** to **Done**. The board and list display the same records. Search checks titles and notes. The progress bar always represents the whole project.

## Run from PowerShell

Start Docker Desktop in Linux container mode. Open PowerShell in this folder, where `docker-compose.yml` is located. Docker Compose v2 is required.

```powershell
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
```

Open [Daymark](http://127.0.0.1:8086) in a browser. The first startup creates seven sample tasks. Click **New task**, type **Prepare the class demo**, select **High**, then click **Create task**. Drag it to **In progress**, or open the card and change **Status** with the keyboard. Switch to **List** and search for **class demo**.

## Check communication and logs

| Service | What it does | How to check it |
| --- | --- | --- |
| `frontend` | Nginx serves the webpage and forwards requests under `/api/` to `backend:8000`. | Open the board on host port 8086. |
| `backend` | Flask handles the REST requests. The PostgreSQL driver uses `PGHOST=db` on port 5432. | Open [the health endpoint](http://127.0.0.1:8086/api/health) to confirm database access. |
| `db` | PostgreSQL stores tasks on the named volume `task_data`. | Compare the SQL rows below with the board. |

All services join the Compose bridge network `daymark`. Only the frontend publishes a host port, bound to the loopback address. The app is designed for local coursework and has no sign-in screen.

```powershell
Invoke-RestMethod http://127.0.0.1:8086/api/health
'SELECT id, title, status FROM tasks ORDER BY id' | docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
docker compose logs --tail 20 frontend backend db
docker inspect --format '{{.State.Health.Status}}' (docker compose ps -q backend)
```

Run the automated API check through Nginx. It creates one temporary task, verifies the changes, then deletes only that task. This command uses Python inside the existing backend container.

```powershell
Get-Content -Raw .\verify.py | docker compose exec -T backend python - http://frontend
```

Alternatively, with Python 3 on the host, run `python verify.py`.

## Check persistence

1. Take a screenshot showing **Prepare the class demo** in progress.
2. Stop all three services, restart them, then retrieve the task.

```powershell
docker compose stop
docker compose ps -a
docker compose up -d --wait
docker compose ps
Invoke-RestMethod http://127.0.0.1:8086/api/tasks | ForEach-Object { $_ } | Where-Object title -eq 'Prepare the class demo'
```

3. Reload the board and check the same task still appears under **In progress**. Capture the reloaded board and the running services.
4. To test complete container replacement, run `docker compose down` and then `docker compose up -d --wait`. Check the task again. **Avoid the `-v` option** because it removes the data volume.
5. Click the task and choose **Delete** to remove the demonstration record. When finished, use `docker compose stop`.

## API reference

| Method and path | Result |
| --- | --- |
| `GET /api/health` | Reads the tasks table and reports database connectivity. |
| `GET /api/tasks` | Lists tasks by due date, then ID. |
| `POST /api/tasks` | Creates a task from JSON. Only `title` is required. |
| `GET /api/tasks/ID` | Fetches one task. |
| `PUT /api/tasks/ID` | Replaces a task and resets omitted fields to their defaults. |
| `PATCH /api/tasks/ID` | Updates only the supplied fields. |
| `DELETE /api/tasks/ID` | Removes a task and returns HTTP 204. |

An example JSON body for a new task follows.

```json
{
  "title": "Rehearse the presentation",
  "details": "Explain how the three containers communicate.",
  "status": "doing",
  "priority": "high",
  "due_date": null
}
```

Use `todo`, `doing` or `done` for status. Priority accepts `low`, `medium` or `high`. Dates use `YYYY-MM-DD` or `null`.

## Configuration

The example credentials are local demonstration values. If you want different settings, copy `.env.example` to `.env` and edit it **before the first start**. The database initializes its user and password once per volume. Changing those values in an existing installation also requires changing the database credentials. Keep `.env` private. If port 8086 is busy, set `TASKS_PORT` to a free port and use that port in the browser and host checks.
