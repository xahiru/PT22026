# Exercise 3 - Student Management System (PHP + MySQL + Docker Compose)

Student: NEHAL_20243120040

A PHP web application to **add, view, update and delete** student records, stored in
MySQL. The PHP/Apache application and MySQL run in separate containers.

## Files

| File | Purpose |
|------|---------|
| `src/db.php` | PDO connection to MySQL using the service name `db`; creates the `students` table |
| `src/index.php` | Add / list / edit / delete students |
| `src/style.css` | Styling |
| `Dockerfile` | `php:8.2-apache` image with the `pdo_mysql` extension and the app code |
| `docker-compose.yml` | `app` (built from the Dockerfile) + `db` (mysql:8.0), volume `sms_db_data` |

## Commands

```bash
# Build and start
docker compose up -d --build
docker compose ps

# Open http://localhost:8081 and add several students

# Verify PHP <-> MySQL communication
docker compose exec db mysql -ustudent_app -psms_pass_2026 school -e "SELECT * FROM students;"

# Restart the containers and check the records are still there
docker compose restart
docker compose down && docker compose up -d     # also keeps data (volume)
```

## Screenshots

See the `screenshots/` folder.
