# Homework 6 - Task Management System

## Architecture
- Frontend: HTML, CSS, JavaScript served by Nginx.
- Backend: Flask REST API.
- Database: MySQL 8.
- Docker Compose creates three separate services on a private Docker bridge network.
- A named Docker volume persists MySQL data.
- Environment variables configure database credentials.
- Nginx proxies browser requests from `/api/` to the backend service.

## Run
```powershell
docker compose up -d --build
docker compose ps
```

Open `http://localhost:8083`.

## Test functionality
1. Add at least two tasks.
2. Edit one task and save the changes.
3. Delete one test task.
4. Leave at least one task in the list.

## Check logs
```powershell
docker compose logs
docker compose logs backend
docker compose logs db
```

## Persistence test
```powershell
docker compose down
docker compose up -d
```
Refresh the website. Previously saved tasks should remain.

IMPORTANT: Do not use `docker compose down -v`, because that removes the persistent database volume.
