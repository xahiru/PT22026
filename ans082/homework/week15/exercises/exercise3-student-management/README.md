# Exercise 3 - Student Management System (PHP + MySQL) with Docker Compose

A CRUD web app: add, view (with search), update and delete students. PHP/Apache and MySQL run in two containers managed by Docker Compose.

| Service | Image | Role | Volume | Host port |
|---|---|---|---|---|
| `app` | built from `app/Dockerfile` (`php:8.3-apache` + `pdo_mysql`) | PHP application | none | 8083 -> 80 |
| `db` | `mysql:8.0` | Database | `db_data` -> `/var/lib/mysql` | none (internal only) |

The PHP code connects to MySQL with host **`db`**, which is the Compose service name (`DB_HOST=db`). Credentials come from `.env` (not committed; `.env.example` lists the variables).

## Files
| Path | Purpose |
|---|---|
| `docker-compose.yml` | Both services, network `sms_net`, volume `db_data` |
| `app/Dockerfile` | PHP + Apache image for the application |
| `app/src/*.php` | `index.php` (list/search), `add.php`, `edit.php`, `delete.php`, `health.php` (DB check), shared `config.php` |
| `db/init.sql` | Creates the `students` table on first start |
| `.env.example` | Variable names for the passwords and port |

Security basics included: prepared statements (no SQL injection), output escaping (no XSS), CSRF token on every POST form, server-side validation, duplicate ID/email handling.

## Requirements checklist
- [x] PHP application: add student information
- [x] PHP application: view registered students
- [x] PHP application: update student information
- [x] PHP application: delete student records
- [x] MySQL database container
- [x] Separate PHP/Apache application container
- [x] Dockerfile for the application
- [x] Docker Compose manages both containers
- [x] App connects to MySQL using the Compose service name (`db`)
- [x] Docker volume for MySQL persistence
- [x] Application accessible in a browser (screenshot)

## How to run (PowerShell, from this folder)
```
copy .env.example .env        # then edit .env and set your own passwords
docker compose up -d --build
docker compose ps
```
Open http://localhost:8083

## Tasks
```
docker compose up -d --build        # build and start
docker compose ps                   # both services running, db healthy
docker compose logs app             # Apache/PHP log
# verify PHP <-> MySQL communication:
#   browser: http://localhost:8083/health.php   (shows host "db", MySQL version, record count)
#   or:      curl.exe http://localhost:8083/health.php?json=1
# add several students in the browser (at least 4), edit one, delete one
"SELECT id, student_id, full_name FROM students;" | docker compose exec -T db sh -c 'mysql -u$MYSQL_USER -p$MYSQL_PASSWORD $MYSQL_DATABASE'
# restart test (no -v!):
docker compose down
docker compose up -d
# the records must still be listed at http://localhost:8083
```
`docker compose down -v` would delete the volume and all records. Do not use it for the persistence test.

## Screenshots (in `screenshots/`)
| File | Shows |
|---|---|
| `ex3-01-compose-up.png` | `docker compose up -d --build` and `docker compose ps` |
| `ex3-02-health.png` | `health.php` showing the connection to host `db` |
| `ex3-03-add.png` | Add student form (filled in) |
| `ex3-04-list.png` | List with several students |
| `ex3-05-edit.png` | Edit form or updated record |
| `ex3-06-delete.png` | After deleting one record |
| `ex3-07-sql-check.png` | SELECT output from MySQL |
| `ex3-08-down-up.png` | `docker compose down` then `up -d` |
| `ex3-09-data-preserved.png` | Same records after the restart |
