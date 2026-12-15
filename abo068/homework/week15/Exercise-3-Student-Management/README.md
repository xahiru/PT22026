# Exercise 3 — Student Management System (PHP + MySQL + Docker Compose)

A two-container CRUD application: a PHP 8.3 / Apache application container and a MySQL 8.0 database container. The app supports adding, viewing, searching, editing, and deleting student records.

## Features

- Add, view, search, update, and delete student records
- Dashboard statistics: total students, number of programs, average GPA, and GPA 3.50+ students
- Server-side validation with inline field errors
- Prepared PDO statements everywhere
- CSRF protection for every POST form
- Password-free local demo with clearly fictional sample records
- Persistent MySQL named volume
- Health checks for both containers
- Responsive custom interface

## Services

| Service | Image / build | Purpose | Host port |
| --- | --- | --- | --- |
| `db` | `mysql:8.0` | Student database | internal 3306 |
| `app` | built from `Dockerfile` | PHP 8.3 / Apache + PDO MySQL | **8083 → 80** |

- Network: `student-mgmt-network`
- Database volume: `student-mgmt-data`
- Container names: `student-mgmt-db`, `student-mgmt-app`

## Project layout

```text
Exercise-3-Student-Management/
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── database/init.sql
└── src/
    ├── bootstrap.php
    ├── config.php
    ├── db.php
    ├── helpers.php
    ├── index.php
    ├── form.php
    ├── delete.php
    ├── app.js
    ├── style.css
    ├── favicon.svg
    └── partials/
        ├── header.php
        └── footer.php
```

## Start the stack

```bash
cp .env.example .env      # optional; Compose already has local defaults
docker compose up -d --build
docker compose ps
```

Open <http://localhost:8083>.

The first database start runs `database/init.sql`, which creates the `students` table and six fictional demo records.

## Database configuration

The application reads its connection settings from environment variables set in Compose:

| Variable | Default | Used by |
| --- | --- | --- |
| `DB_HOST` | `db` | PHP app |
| `DB_PORT` | `3306` | PHP app |
| `DB_NAME` | `student_db` | PHP app |
| `DB_USER` | `student_app` | PHP app |
| `DB_PASSWORD` | `student_pass` | PHP app |
| `MYSQL_DATABASE` | `student_db` | MySQL |
| `MYSQL_USER` | `student_app` | MySQL |
| `MYSQL_PASSWORD` | `student_pass` | MySQL |
| `MYSQL_ROOT_PASSWORD` | `root_pass` | MySQL |

The important Compose lesson is that the PHP container connects to **`db`**, the service name, not `localhost`.

## Exercise tasks

```bash
# Build and start
docker compose up -d --build

# Inspect containers
docker compose ps
docker compose logs --tail=40 app
docker compose logs --tail=20 db

# Add records through the UI at http://localhost:8083/form.php
# Search from http://localhost:8083/

# Restart and confirm that records remain
docker compose restart
# or
docker compose down
docker compose up -d
```

To confirm the database rows directly:

```bash
docker compose exec -T db mysql -ustudent_app -pstudent_pass student_db \
  -e "SELECT id, student_number, full_name, program, gpa FROM students;"
```

## Implemented CRUD flow

| Action | URL | Notes |
| --- | --- | --- |
| View / search | `/index.php` | Search across student number, name, email, phone, and program |
| Add | `/form.php` | Validates unique student number and email |
| Edit | `/form.php?id=<id>` | Reuses the same form |
| Delete | `POST /delete.php` | CSRF-protected and confirmed in the browser |

The verified browser test added “Nora Tan”, edited her program and GPA, added and deleted a temporary record, and searched the directory. “Nora Tan” remains in the persisted demo data.

## Security and data-integrity notes

- All SQL uses PDO prepared statements (`ATTR_EMULATE_PREPARES` is disabled).
- The unique indexes on `student_number` and `email` are enforced by MySQL as well as by PHP.
- Output is escaped with `htmlspecialchars`.
- Sessions protect POST actions with a random CSRF token.
- GPA and year are validated server-side; MySQL check constraints are an extra guard.
- The app container runs Apache as its default web user; the database is not exposed to the host.

## Screenshots

- [`../screenshots/exercise3/students.png`](../screenshots/exercise3/students.png)
- [`../screenshots/exercise3/add-student.png`](../screenshots/exercise3/add-student.png)
- [`../screenshots/exercise3/search.png`](../screenshots/exercise3/search.png)
- [`../screenshots/terminal/exercise3.png`](../screenshots/terminal/exercise3.png)
