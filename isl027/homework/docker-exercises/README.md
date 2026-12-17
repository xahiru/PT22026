# Professional Training - Docker Exercises

## Student Information

- Name: ISLAM MD JIARUL
- Branch: isl027
- University: Yunnan University
- Major: Software Engineering

## Exercise 1 - Personal Portfolio

A responsive personal portfolio built with HTML, CSS and JavaScript and deployed using Nginx.

Features:
- Home, About, Projects and Contact sections
- Light and dark modes
- Responsive layout
- Docker container deployment

Run from the exercise1 directory:

    docker build -t jiarul-portfolio:1.0 .
    docker run -d --name jiarul-portfolio -p 127.0.0.1:8081:80 jiarul-portfolio:1.0

URL: http://127.0.0.1:8081

## Exercise 2 - WordPress and MySQL

A WordPress portfolio website deployed using two Docker Compose services.

Features:
- WordPress and MySQL containers
- Home, About and Projects pages
- Environment-based database configuration
- Persistent WordPress and MySQL volumes
- Container restart and content persistence

Run from the exercise2 directory:

    Copy-Item .env.example .env
    docker compose up -d --wait

Replace the example passwords in .env with strong local passwords before starting.

URL: http://127.0.0.1:8082

Complete WordPress installation using portfolio_admin as the administrator username.

Create the website pages:

    Get-Content seed-site.php -Raw | docker compose exec -T wordpress php

## Exercise 3 - StudentDesk

A student management system developed using PHP, Apache and MySQL.

Features:
- Add, view, update and delete student records
- Server-side input validation
- Prepared SQL statements
- Duplicate record prevention
- CSRF protection
- Persistent MySQL storage

Run from the exercise3 directory:

    Copy-Item .env.example .env
    docker compose up -d --build --wait

Replace the example passwords in .env with strong local passwords before starting.

URL: http://127.0.0.1:8083

## Verification Results

| Test | Result |
|---|---|
| Portfolio browser access | Passed |
| Static resource availability | Passed |
| Nginx container deployment | Passed |
| WordPress database connectivity | Passed |
| WordPress page creation | Passed |
| WordPress restart and persistence | Passed |
| PHP syntax validation | Passed |
| Student CRUD operations | Passed |
| PHP and MySQL connectivity | Passed |
| Student database persistence | Passed |
| Original record preservation | Passed |

## Screenshots

Each exercise includes a screenshots directory containing application and Docker verification evidence.

## Security and Configuration

Local .env files are excluded from version control.
Example environment files are provided for reproduction.

These applications are intended for local academic demonstrations.
