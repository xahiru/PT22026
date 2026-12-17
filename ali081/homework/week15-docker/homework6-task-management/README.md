# TaskFlow — Multi-Container Task Management System

## Professional Training — Homework 6

**Author:** Alizada Mohammad  
**University:** Yunnan University  
**Major:** Software Engineering

## Introduction

TaskFlow is a web-based task management application developed to demonstrate multi-container architecture, REST API communication, Docker networking and persistent database storage.

## Features

- Create, view, update and delete tasks
- Task priorities and deadlines
- Task completion management
- Search and status filtering
- Dashboard statistics
- REST API communication
- Persistent MySQL database storage

## System Architecture

The application consists of three independent Docker containers:

| Service | Technology | Responsibility |
|---|---|---|
| Frontend | Nginx, HTML, CSS, JavaScript | User interface |
| Backend | Python Flask | REST API and application logic |
| Database | MySQL 8.4 | Persistent task records |

The containers communicate through a dedicated Docker bridge network.

## Installation

1. Install and start Docker Desktop.
2. Copy `.env.example` to `.env`.
3. Replace the placeholder passwords with unique local database passwords.
4. Run `docker compose up -d --build`.
5. Open http://localhost:8085.

## REST API

| Method | Endpoint | Function |
|---|---|---|
| GET | /api/health | Connectivity check |
| GET | /api/tasks | Retrieve tasks |
| POST | /api/tasks | Create task |
| PUT | /api/tasks/{id} | Update task |
| DELETE | /api/tasks/{id} | Delete task |

## Container Management

- Start: `docker compose up -d`
- List: `docker compose ps`
- View logs: `docker compose logs`
- Stop: `docker compose stop`
- Restart: `docker compose start`
- Remove containers: `docker compose down`

## Data Persistence

MySQL records are stored in the `taskflow_db_data` named volume. The volume preserves task information when containers are stopped or recreated.

Do not use `docker compose down -v` unless database deletion is intentional.

## Security and Limitations

Database credentials are configured using environment variables. The actual `.env` file is excluded from Git.

Only the frontend port is published to the host. SQL queries use parameterized statements, and application inputs are validated.

This application is intended for local educational demonstrations. It does not provide production authentication, authorization or HTTPS.

## Testing Evidence

Real application and Docker execution screenshots are collected in the screenshots directory.