# Student Management System

**Docker Compose Assignment - Exercise 3**

- **Student:** Mhania Hatim
- **Student ID:** 20243120016

A simple Student Management System built with PHP 8.2 (Apache) and MySQL 8.0 and deployed with Docker Compose. The PHP application runs in one container and communicates with a separate MySQL container through the Compose service name `db`. A named Docker volume keeps the database data across container restarts and across `docker compose down` / `docker compose up` cycles.

## Features

- Add new student records with server-side validation.
- View all registered students in a directory table.
- Update existing student information.
- Delete student records through a POST form with a confirmation prompt.
- Dashboard statistics: total students, number of degree programs, and first-year students.
- Unique email enforcement at both the application and database level.
- Prepared statements for every database query that uses user input.
- HTML output escaped with `htmlspecialchars` through a shared `e()` helper.
- Validation feedback next to each field, plus flash messages after add, update, and delete actions.
- Automatic database connection retries, with a friendly 503 page if MySQL is still unavailable, so the first boot does not produce a fatal error page.
- Responsive, professional interface with no external fonts, CDNs, or PHP dependencies.
- Dockerized PHP/Apache application with a separate MySQL container and persistent volume.

## Architecture

```text
Browser
   |  http://localhost:8082
   v
web container  (PHP 8.2 + Apache, port 80)
   |  mysqli connection: DB_HOST=db, DB_PORT=3306
   v
db container   (MySQL 8.0, port 3306)
   |
   v
mysql_data volume  (/var/lib/mysql)
```

`docker-compose.yml` starts both services on the default Compose network. The web container receives `DB_HOST=db`, so Docker's internal DNS resolves the database service by its Compose service name. MySQL is not published to the host; only the web application is exposed, on port 8082 by default.

## Folder structure

```text
.
├── db/
│   └── init.sql              # Students table and three sample records
├── screenshots/              # Application screenshots (see Screenshots section)
├── src/
│   ├── add.php               # Add student form and insert logic
│   ├── db.php                # Connection helper, validation, and shared layout helpers
│   ├── delete.php            # POST-only delete handler
│   ├── edit.php              # Edit form and update logic
│   ├── index.php             # Student directory and dashboard
│   └── style.css             # Responsive interface styles
├── .env.example              # Documented environment overrides
├── .gitignore
├── docker-compose.yml        # Web + MySQL services and the mysql_data volume
├── Dockerfile                # PHP 8.2/Apache image with mysqli enabled
└── README.md
```

## Requirements

- Docker Desktop (Windows/macOS) or Docker Engine with Docker Compose v2.
- Port 8082 available on the host. This can be changed with `WEB_PORT`.
- No local PHP, MySQL, Composer, or `.env` file is required.

## Run the application

Run all commands from the project root (the folder containing `docker-compose.yml`).

```bash
# Build the PHP/Apache image and start both containers
docker compose up -d --build

# Confirm that the web container is running and the database is healthy
docker compose ps
```

Open the application in a browser:

**http://localhost:8082**

On the first start, the MySQL image creates the database, runs `db/init.sql`, and inserts three sample students. The web container waits for the database healthcheck through `depends_on: condition: service_healthy`, and `db.php` also retries the connection for up to 30 attempts (2 seconds apart by default). The first build may take a minute or two because `mysqli` is compiled into the image.

The stack works with no local `.env` file because every value in `docker-compose.yml` has a default.

To stop the stack while keeping the database records:

```bash
docker compose down
```

## Configuration

All settings are optional. To override a default, copy `.env.example` to `.env` and edit it:

```bash
cp .env.example .env            # macOS / Linux / Git Bash
Copy-Item .env.example .env     # Windows PowerShell
```

Docker Compose reads `.env` automatically from the project root. The file is listed in `.gitignore`.

| Variable | Default | Used by | Purpose |
| --- | --- | --- | --- |
| `WEB_PORT` | `8082` | Compose | Host port mapped to port 80 of the web container. |
| `DB_HOST` | `db` | `web` (fixed in Compose) | Compose service name of the MySQL container. Not read from `.env`. |
| `DB_PORT` | `3306` | `web` (fixed in Compose) | MySQL port inside the Compose network. Not read from `.env`. |
| `DB_NAME` | `student_management` | `web`, `db` | Database name (`DB_NAME` for PHP, `MYSQL_DATABASE` for MySQL). |
| `DB_USER` | `student_app` | `web`, `db` | Application database user. |
| `DB_PASSWORD` | `student_pass` | `web`, `db` | Password for the application database user. |
| `MYSQL_ROOT_PASSWORD` | `root_pass` | `db` | MySQL root password; used by the healthcheck and manual administration. |
| `DB_CONNECT_ATTEMPTS` | `30` | `web` | Number of connection attempts made by `db()` before giving up. |
| `DB_CONNECT_DELAY` | `2` | `web` | Seconds between connection attempts. |

The credentials above are local assignment defaults, not production secrets.

**Changing database credentials after the first start:** MySQL applies `MYSQL_DATABASE`, `MYSQL_USER`, and `MYSQL_PASSWORD` only when it initialises an empty data volume. If you change `DB_NAME`, `DB_USER`, or `DB_PASSWORD` later, reset the volume with `docker compose down -v` before starting again. This deletes all stored records.

## Database

The connection helper in `src/db.php` reads `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` from the container environment with sensible defaults, connects with `mysqli`, and uses `utf8mb4`. It retries failed connections before throwing an error; the pages catch that error and display a friendly "database is not ready" page instead of a PHP fatal error.

`db/init.sql` creates the `students` table. The columns used by the PHP code match this schema exactly:

| Column | Type | Notes |
| --- | --- | --- |
| `id` | `INT UNSIGNED AUTO_INCREMENT` | Primary key. |
| `full_name` | `VARCHAR(120)` | Student's full name. |
| `email` | `VARCHAR(190)` | Required and unique (`uq_students_email`). |
| `phone` | `VARCHAR(30)` | Contact phone number. |
| `major` | `VARCHAR(120)` | Degree program or major. |
| `year_of_study` | `TINYINT UNSIGNED` | `CHECK` constraint: 1 to 6. |
| `created_at` | `TIMESTAMP` | Defaults to the current timestamp. |

Three sample records are inserted on first initialisation: Amina El Idrissi (Computer Science, Year 2), Youssef Benali (Software Engineering, Year 3), and Sofia Marzouk (Information Systems, Year 1). The table uses `utf8mb4_unicode_ci`, so email uniqueness is checked case-insensitively.

## Using the application

- **Student Directory (`index.php`):** shows the dashboard statistics and the full student table with Edit and Delete actions.
- **Add Student (`add.php`):** validates required fields, the email format, the phone format, and a year of study between 1 and 6. Emails must be unique. A successful insert redirects to the directory with a success message.
- **Edit Student (`edit.php?id=…`):** loads the existing record, applies the same validation, and updates it with a prepared statement. The unique email rule is enforced again.
- **Delete:** each row has a POST form that targets `delete.php`. JavaScript asks for confirmation before submitting. The handler rejects GET requests and uses a prepared statement to delete by ID.

## Verify that PHP communicates with MySQL

1. Start the stack and confirm both services are running:

   ```bash
   docker compose up -d --build
   docker compose ps
   ```

   The database service should show `healthy`, and the web service should show port `8082` published.

2. Check the database log for a ready message:

   ```bash
   docker compose logs --tail=30 db
   ```

   Look for `ready for connections`.

3. Open **http://localhost:8082**. The three sample records from `init.sql` appear in the table. They can only reach the page through the PHP application's MySQL connection, which confirms communication between the web and db containers.

4. Optionally, run a query through the same PHP connection helper inside the web container:

   ```bash
   docker compose exec web php -r "require '/var/www/html/db.php'; echo db()->query('SELECT COUNT(*) FROM students')->fetch_row()[0], PHP_EOL;"
   ```

   The output is the current number of students (3 right after the first start). This proves that the PHP container resolves `db` and authenticates to MySQL.

5. Optionally, inspect the database directly in the MySQL container (default credentials shown):

   ```bash
   docker compose exec db mysql -u root -proot_pass student_management -e "SELECT id, full_name, email, major, year_of_study FROM students;"
   ```

6. Add, edit, and delete a few records in the browser and confirm that the directory and the query output change accordingly. The task requirement to "verify communication between the PHP application and MySQL container" is demonstrated by the sample rows appearing in the browser, successful add/update/delete operations, and the PHP connection check above.

## Persistence verification

The named volume `mysql_data` is mounted at `/var/lib/mysql`, so records survive container restarts and container removal. `init.sql` runs only when the volume is first created.

1. Add a new student through **Add Student** and note the record.
2. Restart both containers:

   ```bash
   docker compose restart
   docker compose ps
   ```

   Wait until the database is healthy again, refresh **http://localhost:8082**, and confirm the record is still listed.

3. Remove and recreate the containers without deleting the volume:

   ```bash
   docker compose down
   docker compose up -d
   ```

   Refresh the page. The record is still present because `docker compose down` without `-v` keeps the named volume.

4. Inspect the volume (its name is prefixed with the Compose project name, for example `exercise3-student-management_mysql_data`):

   ```bash
   docker volume ls
   ```

**Important:** `docker compose down -v` deletes the volume and all student data. Use it only when you want a clean database:

```bash
docker compose down -v
docker compose up -d --build
```

After that reset, the database is recreated and the three sample records from `db/init.sql` are inserted again.

## Useful Docker commands

| Command | Purpose |
| --- | --- |
| `docker compose up -d --build` | Build the PHP image and start both containers in the background. |
| `docker compose ps` | Show service status, health, and the published port. |
| `docker compose logs -f web` | Follow Apache/PHP logs. |
| `docker compose logs -f db` | Follow MySQL logs. |
| `docker compose restart` | Restart both containers without removing them (data stays). |
| `docker compose stop` | Stop the containers without removing them. |
| `docker compose down` | Stop and remove containers and the network; keep the data volume. |
| `docker compose down -v` | Also remove the `mysql_data` volume and erase all records. |
| `docker compose build --no-cache web` | Rebuild the PHP/Apache image from scratch. |
| `docker compose exec web bash` | Open a shell in the running application container. |
| `docker compose exec web php -r "require '/var/www/html/db.php'; echo db()->query('SELECT COUNT(*) FROM students')->fetch_row()[0], PHP_EOL;"` | Count students using the application's PHP database helper. |
| `docker compose exec db mysql -u root -proot_pass student_management -e "SELECT id, full_name, email, major, year_of_study FROM students;"` | Query the students table inside the MySQL container. |

If you override credentials in `.env`, substitute those values in the manual MySQL commands.

## Troubleshooting

- **Port 8082 is already in use:** set a different port in `.env` (for example `WEB_PORT=8083`), then run `docker compose up -d`. Open `http://localhost:8083`.
- **The page reports that the database is not ready:** MySQL may still be starting or initialising. Wait a few seconds and refresh. Check `docker compose ps` and `docker compose logs db`. If startup is slow on your machine, increase `DB_CONNECT_ATTEMPTS` or `DB_CONNECT_DELAY`.
- **Database login fails after changing `.env`:** the existing volume still has the old users and database. Reset it with `docker compose down -v` (this deletes records) and start again.
- **Changes to PHP or CSS are not visible:** the source is copied into the image at build time, so rebuild with `docker compose up -d --build` after editing files under `src/`.

## Screenshots

All screenshots are stored in `./screenshots/` and were captured from the running containers
on 16 December 2026. The terminal-style images show the actual captured command output.

### 1. Containers running (`docker compose ps`)

![Docker Compose services running](screenshots/01-docker-ps.png)

### 2. Student directory with dashboard statistics

![Student directory and dashboard](screenshots/02-home.png)

### 3. Add Student form

![Add Student form](screenshots/03-add-student.png)

### 4. New student added successfully

![Student added with success message](screenshots/04-student-added.png)

### 5. Edit Student form

![Edit Student form](screenshots/05-edit-student.png)

### 6. Student updated successfully

![Updated student shown in the directory](screenshots/06-student-updated.png)

### 7. Student deleted successfully

![Student deleted with success message](screenshots/07-student-deleted.png)

### 8. PHP application communicating with MySQL

![PHP-to-MySQL connection verification](screenshots/08-php-mysql-verification.png)

### 9. Containers restarted and records still present

![Records surviving a container restart](screenshots/09-restart-persistence.png)

### 10. Student list after the restart

![Student list after restarting the containers](screenshots/10-persistence-site.png)
