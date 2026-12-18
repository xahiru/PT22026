# Week 15 - Docker and Containerization (ans082)

Student: ANSARI MOHAMMAD ESA (ID 20243120082)

| Part | Folder | What it is | Host port | Status |
|---|---|---|---|---|
| Exercise 1 | `exercise1-portfolio/` | Portfolio website served by Nginx (single container) | 8081 | Done |
| Exercise 2 | `exercise2-wordpress/` | WordPress + MySQL with Docker Compose, two volumes | 8082 | Done |
| Exercise 3 | `exercise3-student-management/` | PHP/Apache + MySQL student CRUD app with Docker Compose | 8083 | Done |
| Optional Exercise 4 | `optional-exercise4-github-profile/` | GitHub profile homepage | - | Done (optional): see optional-exercise4-github-profile/README.md |
| Homework 5 | `homework5-ml-app/` | Spam classifier (scikit-learn + FastAPI) in one container, accuracy 98.35% | 8084 | Done |
| Homework 6 | `homework6-multicontainer/` | Task Management app: Nginx frontend, FastAPI backend, MySQL, one Compose file | 8085 / 8086 | Done |

Each folder has its own README with the exact commands to build and run it, a screenshot table, and a `screenshots/` folder with the evidence.

## Requirements
- Docker Desktop (tested on Windows 11, Docker Compose v2).
- Compose projects need a `.env` file: copy `.env.example` to `.env` and set your own passwords. `.env` files are never committed.

## Quick start
```
cd exercise2-wordpress          # or exercise3-student-management / homework6-multicontainer
copy .env.example .env
docker compose up -d --build
docker compose ps
```
Exercise 1 and Homework 5 use plain `docker build` / `docker run` (see their READMEs).
