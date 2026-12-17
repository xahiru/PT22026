# StudentHub — Student Management System

## Professional Training — Week 15, Exercise 3

**Author:** Alizada Mohammad  
**University:** Yunnan University  
**Major:** Software Engineering

## Project Overview

StudentHub is a web-based student management application developed using PHP, Apache and MySQL. The application demonstrates containerization, database connectivity and persistent storage using Docker Compose.

## Features

- Register students
- View student records
- Update student information
- Delete student records
- Search students
- Dashboard statistics
- Input validation
- Persistent database storage

## Technologies

- PHP 8.3
- Apache
- MySQL 8.4
- HTML and CSS
- Docker
- Docker Compose

## Architecture

The application uses two separate Docker containers. The PHP application communicates with the MySQL database using the Docker Compose service name `db`.

A named Docker volume preserves student information when containers are stopped or recreated.

## Installation

1. Install Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Replace the placeholder database passwords with unique local passwords.
4. Run `docker compose up -d --build`.
5. Open http://localhost:8083.

## Docker Commands

- Build and start: `docker compose up -d --build`
- List containers: `docker compose ps`
- View logs: `docker compose logs`
- Stop containers: `docker compose stop`
- Restart containers: `docker compose start`
- Remove containers: `docker compose down`

Do not use `docker compose down -v` unless you intentionally want to delete the database records.

## Security

Database credentials are stored in a private `.env` file that must not be committed to GitHub. SQL operations use prepared statements, and user input is validated.

This application is designed for local educational use and does not include production authentication or authorization.

## Testing

The application should be tested for all CRUD operations, database connectivity, container restart and data persistence.

Actual testing screenshots are stored in the `screenshots` directory.