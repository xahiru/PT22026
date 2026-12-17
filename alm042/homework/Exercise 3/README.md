# Exercise 3 - Deploy a Web Application with a Database

A simple Student Management System built with PHP and MySQL, deployed using Docker Compose.

## Architecture

```text
Exercise 3/
├── Dockerfile
├── docker-compose.yml
├── db/
│   └── init/
│       ├── 01-schema.sql
│       └── 02-seed.sql
├── src/
│   ├── index.php
│   ├── add.php
│   ├── edit.php
│   ├── delete.php
│   ├── db.php
│   ├── functions.php
│   ├── header.php
│   ├── footer.php
│   └── style.css
├── screenshots/
│   ├── docker-compose-ps.png
│   ├── students-list.png
│   ├── student-add.png
│   └── student-edit.png
└── README.md
```

### Services

| Service | Image | Purpose | Host port |
| --- | --- | --- | --- |
| `web` | Built from `Dockerfile` (`php:8.2-apache`) | PHP/Apache application | `8083` |
| `db` | `mysql:8.0` | MySQL database | internal only |

### Dockerfile

The application image is based on `php:8.2-apache`. The `pdo` and `pdo_mysql` extensions are installed
so PHP can connect to MySQL through PDO, then the `src/` directory is copied into the Apache web root.

### Compose configuration

- `web` and `db` run in separate containers.
- The PHP application connects to MySQL using the service name `db` (`DB_HOST=db`).
- Database credentials are passed as environment variables.
- The `db_data` named volume persists the MySQL data.
- The SQL files in `db/init/` are imported on the first database start.
- MySQL has a health check, and `web` starts after MySQL becomes healthy.
- The application is exposed on host port `8083`.

## Run the application

```bash
docker compose up -d --build
docker compose ps
```

Open <http://localhost:8083>.

The initial database contains five sample students from `db/init/02-seed.sql`.

## Features

- **View** all students with a searchable table.
- **Add** a student with server-side validation and a unique email constraint.
- **Edit** an existing student.
- **Delete** a student after a confirmation prompt.
- The page shows the total number of students and the number of distinct courses.

### Routes

| Route | Method | Description |
| --- | --- | --- |
| `/index.php` | GET | Student list and search |
| `/add.php` | GET / POST | Add a student |
| `/edit.php?id=<id>` | GET / POST | Edit a student |
| `/delete.php` | POST | Delete a student |

The application uses PDO prepared statements and escapes all output with `htmlspecialchars`.

## Tasks performed

### Build and start with Docker Compose

```bash
docker compose up -d --build
docker compose ps
```

### Verify communication between PHP and MySQL

The web container reads and writes student rows through the `db` service. The terminal screenshot shows
the five sample students stored in MySQL while both containers are running.

### Add, update and delete records

The CRUD flow was tested by adding two students, updating one student's phone and course, and deleting
one student. The final list and edit form are shown in the screenshots.

### Restart and verify persistence

```bash
docker compose stop
docker compose start
```

After the restart, all five student records were still present because the database is stored in the
`db_data` volume. The full stack was also recreated from scratch with `docker compose down -v` and
`docker compose up -d`; the schema and seed files restored the initial five records.

## Clean start

```bash
docker compose down -v
docker compose up -d
```

## Screenshots

### Student list

![Student list](screenshots/students-list.png)

### Add student form

![Add student form](screenshots/student-add.png)

### Edit student form

![Edit student form](screenshots/student-edit.png)

### Running containers and database records

![Docker Compose services and student records in MySQL](screenshots/docker-compose-ps.png)
