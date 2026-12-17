# CourseHub - Student Course Registration System

## Overview

CourseHub is a multi-container academic management application developed for Professional Training Homework 6.

## Features

- Academic management dashboard
- Student creation and directory
- Course catalog and search
- Course registration and cancellation
- Duplicate registration prevention
- Course capacity enforcement
- Available seat calculation
- Automatic browser launcher
- Persistent database storage

## Architecture

| Service | Technology | Container Port |
|---|---|---|
| Frontend | Nginx, HTML, CSS, JavaScript | 80 |
| Backend | Python 3.11, Flask REST API | 5000 |
| Database | MySQL 8.4 | 3306 |

The frontend is exposed through host port 8086.
All services communicate through a Docker bridge network.
MySQL records are stored in a named persistent volume.

## Database Design

The database contains three relational tables:

- students
- courses
- registrations

Primary keys, foreign keys and unique constraints maintain data integrity.

The sample records are fictional demonstration data.

## Installation and Execution

Requirements: Docker Desktop, Docker Compose and Python 3.11.

Create the local environment configuration:

    Copy-Item .env.example .env

Start the application:

    python app.py

The browser opens automatically when the application is healthy.

Application URL: http://127.0.0.1:8086

Alternatively:

    docker compose up -d --build --wait

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Application health |
| GET | /api/students | List students |
| POST | /api/students | Create student |
| GET | /api/courses | List courses |
| GET | /api/registrations | List registrations |
| POST | /api/registrations | Register student |
| DELETE | /api/registrations/{id} | Cancel registration |

## Docker Management

    docker compose ps
    docker compose logs
    docker compose stop
    docker compose up -d --wait
    docker volume ls
    docker network ls

Database records are preserved across container restarts.

## Testing and Verification

| Test | Result |
|---|---|
| Database connectivity | Passed |
| REST API integration | Passed |
| Student creation | Passed |
| Duplicate student prevention | Passed |
| Course registration | Passed |
| Duplicate registration prevention | Passed |
| Registration cancellation | Passed |
| Invalid registration rejection | Passed |
| Course capacity enforcement | Passed |
| Available seat calculation | Passed |
| Container stop and restart | Passed |
| Database persistence | Passed |
| Original data preservation | Passed |

## Screenshots

- [Persistence verification](screenshots/01_persistence_verification.png)
- [Docker services](screenshots/02_docker_services.png)
- [Dashboard](screenshots/03_dashboard.png)
- [Course catalog](screenshots/04_course_catalog.png)
- [Student management](screenshots/05_student_management.png)
- [Course registration](screenshots/06_course_registration.png)

## Limitations

The application is intended for local academic demonstration.
Authentication and production-grade deployment are outside the current scope.

## Author

ISLAM MD JIARUL

Software Engineering, Yunnan University
