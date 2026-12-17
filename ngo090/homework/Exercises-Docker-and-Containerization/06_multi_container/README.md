# Task Management System

This project is Question 6: a multi-container web application using Docker Compose.

<p align="center">
  <img src="screenshoots/img3.png" alt="Screenshot" width="600">
</p>

The system is a Task Management System that allows users to:

- Create tasks
- View tasks
- Mark tasks as completed
- Delete tasks
- Store tasks persistently in MySQL

## Architecture

The application uses three containers:

```text
Browser
   ↓ http://localhost:8083
Frontend container: Nginx, HTML, CSS, JavaScript
   ↓ REST API, http://localhost:5001
Backend container: Python and Flask
   ↓ Docker Compose network, service name: db
Database container: MySQL
```

## Project structure

```text
06_multi_container/
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── backend/
│   ├── app.py
│   └── requirements.txt
├── database/
│   └── init.sql
├── container/
│   ├── frontend.Dockerfile
│   └── backend.Dockerfile
├── screenshoots/
├── docker-compose.yml
└── README.md
```

## Services and ports

| Service | Purpose | Address |
|---|---|---|
| Frontend | Serves the web interface with Nginx | <http://localhost:8083> |
| Backend | Provides the Flask REST API | <http://localhost:5001> |
| Database | Stores task records in MySQL | Internal Docker network |

## Start the application

Open PowerShell in this folder and run:

```powershell
docker compose up -d --build
```

Check all services:

```powershell
docker compose ps
```

Open the application:

<http://localhost:8083>

## Application features

The frontend communicates with the Flask backend using REST API requests:

- `GET /api/tasks`: list tasks
- `POST /api/tasks`: create a task
- `PUT /api/tasks/<id>`: update a task status
- `DELETE /api/tasks/<id>`: delete a task
- `GET /api/health`: check backend availability

The frontend provides Home and Tasks tabs, a task summary, an add-task modal, completion controls, and delete controls.

## Database

The MySQL database is named `tasks_db` and contains a `tasks` table with:

- `id`: primary key
- `title`: task title
- `description`: task details
- `status`: `pending` or `completed`
- `created_at`: creation timestamp

The `mysql_data` Docker volume preserves task records when containers are stopped or recreated.

## Stop and restart

Stop the services without deleting data:

```powershell
docker compose stop
```

Start them again:

```powershell
docker compose start
```

Remove the containers while keeping the volume:

```powershell
docker compose down
```

Avoid `docker compose down -v` unless you intentionally want to delete the database volume and all stored tasks.

## Logs

```powershell
docker compose logs
docker compose logs frontend
docker compose logs backend
docker compose logs db
```

## Screenshots

Screenshots showing the running application and the three Docker containers are stored in the `screenshoots` folder.
