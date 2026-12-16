# Task Management System

## Overview
A web-based Task Management System developed using HTML, CSS, JavaScript, Python Flask, MySQL, and Docker Compose.

## Features
- Add new tasks
- View all tasks
- Update existing tasks
- Delete tasks
- Store tasks in MySQL database
- Persistent database storage using Docker volumes

## Technologies
- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask REST API
- Database: MySQL 8
- Web Server: Nginx
- Containerization: Docker and Docker Compose

## Project Structure
- frontend/ – Frontend application and Nginx configuration
- backend/ – Flask API and Dockerfile
- docker-compose.yml – Multi-container configuration
- README.md – Project documentation

## How to Run

Build and start all containers:

```bash
docker compose up -d --build
```

Open the application:

http://localhost:3001

View running containers:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs
```

Stop containers:

```bash
docker compose down
```

Start again:

```bash
docker compose up -d
```

## Database Persistence
MySQL records are stored in the Docker volume named `task_data`. The volume is retained when containers are stopped or removed using `docker compose down`.

## API Endpoints
- GET /api/tasks – View all tasks
- POST /api/tasks – Add a task
- PUT /api/tasks/{id} – Update a task
- DELETE /api/tasks/{id} – Delete a task
