# Student Management System

This project is Exercise 3: a PHP and MySQL web application deployed with Docker Compose.

<p align="center">
  <img src="screenshoots/img2.png" alt="Screenshot" width="600">
</p>

The application allows users to:

- Add student records
- View registered students
- Search by student ID, name, email, or department
- Update student information
- Delete student records

## Architecture

The project uses two containers:

```text
Browser
   ↓ http://localhost:8082
PHP and Apache application container
   ↓ Docker Compose network, service name: db
MySQL database container
```

## Project structure

```text
03_web_app/
├── app/
│   ├── db.php
│   └── index.php
├── container/
│   └── Dockerfile
├── database/
│   └── init.sql
├── docker-compose.yml
├── screenshoots/
└── README.md
```

## Run the application

Open PowerShell in this folder:

```powershell
docker compose up -d --build
```

Check the containers:

```powershell
docker compose ps
```

Open the application in a browser:

<http://localhost:8082>

## Database

The MySQL database is named `students`.

The `students` table contains:

- `id`: a unique primary key in the format `2026XX`, such as `202601`
- `name`: the student name
- `email`: the student email address
- `department`: the student department
- `created_at`: the record creation time

Student IDs continue increasing even when a student is deleted. The `student_id_sequence` table stores the next available ID.

The MySQL data is stored in the Docker volume `mysql_data`, so records remain available after the containers are stopped and restarted.

## Stop and restart

Stop the containers without deleting data:

```powershell
docker compose stop
```

Start them again:

```powershell
docker compose start
```

To stop and remove the containers while keeping the database volume:

```powershell
docker compose down
```

Avoid using `docker compose down -v` unless you intentionally want to delete the stored database data.

## Logs

```powershell
docker compose logs
docker compose logs app
docker compose logs db
```

## Screenshots

Screenshots of the application and running containers are stored in the `screenshoots` folder.
