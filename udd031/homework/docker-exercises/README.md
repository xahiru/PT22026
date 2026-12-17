# Professional Training – Week 15: Docker and Containerization

**Student:** Mejbah Uddin (udd031)
**Course:** Professional Training 2 – Intermediate Level
**Instructor:** Ahmed Zahir

All exercises were built and tested with Docker Engine 29.1.3 and Docker Compose v2.40.3 on Ubuntu 24.04 (WSL2). Each exercise/homework has its own `screenshots/` folder with proof of the running containers, logs and websites.

## Folder structure

```
docker-exercises/
├── exercise1/
│   ├── screenshots/
│   ├── Dockerfile
│   ├── index.html
│   ├── script.js
│   └── style.css
├── exercise2/
│   ├── screenshots/
│   ├── .env.example
│   ├── docker-compose.yml
│   └── seed-site.php
├── exercise3/
│   ├── screenshots/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── init.sql
│   └── src/
├── homework5/
│   ├── screenshots/
│   ├── Dockerfile
│   ├── app.py
│   ├── model.pkl
│   ├── requirements.txt
│   ├── templates/
│   └── train_model.py
├── homework6/
│   ├── screenshots/
│   ├── backend/
│   ├── db/
│   ├── docker-compose.yml
│   └── frontend/
└── README.md
```

## Ports

| Application | URL |
| --- | --- |
| Exercise 1 – Portfolio | http://localhost:8081 |
| Exercise 2 – WordPress | http://localhost:8082 |
| Exercise 3 – Student Management | http://localhost:8083 |
| Homework 5 – ML App | http://localhost:5000 |
| Homework 6 – Book Frontend | http://localhost:8084 |
| Homework 6 – Backend API | http://localhost:8085/api/books |

---

## Exercise 1: Containerize a Personal Portfolio Website

The website has four sections: Home, About, Projects and Contact (`index.html`, `style.css`, `script.js`). The `Dockerfile` uses the `nginx:alpine` image and copies the website files into `/usr/share/nginx/html`.

**How to run**

```bash
cd exercise1
docker build -t portfolio-website:1.0 .
docker run -d --name portfolio-website -p 8081:80 portfolio-website:1.0
```

Open http://localhost:8081.

**What was done**
- Built the image `portfolio-website:1.0` and ran the container with port 8081 mapped to container port 80.
- Checked the website in the browser and listed the running container with `docker ps`.
- Stopped and removed the container with `docker stop portfolio-website` and `docker rm portfolio-website`.
- Rebuilt the image and started the container again, and the website loaded normally.

**Screenshots** (`exercise1/screenshots/`)
- `01-ex1-website.png` – portfolio website in the browser
- `02-ex1-build-run.png` – build, run and `docker ps`
- `03-ex1-stop-remove.png` – stop and remove the container
- `04-ex1-restart.png` – rebuild and restart

---

## Exercise 2: Deploy WordPress Using Docker Compose

`docker-compose.yml` has two services: `wordpress` (port `${WORDPRESS_PORT}` → 80) and `db` (MySQL 8.0). The database name, user, password and port are kept in a `.env` file (template: `.env.example`). Two named volumes (`db_data` and `wp_data`) keep the database and website files safe. MySQL has a health check, and WordPress waits for the database to become healthy before starting.

`seed-site.php` is a small WordPress script that creates the **Home**, **About** and **Contact** pages, sets Home as the front page and turns on clean page URLs.

**How to run**

```bash
cd exercise2
cp .env.example .env
docker compose up -d
docker compose ps
```

Open http://localhost:8082 and finish the WordPress installation in the browser. Then run the seed script:

```bash
docker compose exec -T wordpress php /var/www/html/seed-site.php
```

During testing the site was installed with admin user `admin` / `adminpass`.

**What was done**
- Started both containers with `docker compose up -d` and checked them with `docker compose ps`.
- Installed WordPress and ran `seed-site.php` to create the three pages: **Home**, **About** and **Contact**.
- Verified that WordPress is connected to MySQL (the pages are stored in `wp_posts` and all pages return HTTP 200).
- Stopped and restarted the containers with `docker compose stop` / `docker compose start`. After the restart the pages were still there, which shows the volumes are working.

**Screenshots** (`exercise2/screenshots/`)
- `05-ex2-wordpress-home.png`, `06-ex2-wordpress-about.png`, `07-ex2-wordpress-contact.png` – the three pages
- `08-ex2-compose-up.png` – `docker compose ps` and WordPress logs
- `09-ex2-pages.png` – seed script output, pages in MySQL and HTTP checks
- `10-ex2-persistence.png` – stop, start and data still in MySQL

---

## Exercise 3: Deploy a Web Application with a Database (Student Management System)

A small PHP + MySQL CRUD application.

- `src/index.php` – add a student and list all students
- `src/edit.php` – update a student
- `src/delete.php` – delete a student
- `src/db.php` – PDO connection; it reads `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` from environment variables and connects to the Compose service name **`db`**
- `Dockerfile` – `php:8.2-apache` with the `mysqli`, `pdo` and `pdo_mysql` extensions
- `init.sql` – creates the `students` table on first start
- `docker-compose.yml` – `web` (port 8083 → 80) and `db` (MySQL 8.0) with the named volume `sms_db_data`

**How to run**

```bash
cd exercise3
docker compose up -d --build
```

Open http://localhost:8083.

**What was done**
- Built and started the app with `docker compose up -d --build`.
- Added four students, edited one record and deleted another one through the app. The list then showed 3 students.
- Checked the Apache access logs to confirm the requests reached the PHP container.
- Restarted the containers with `docker compose restart` and confirmed that all records were still in MySQL.

**Screenshots** (`exercise3/screenshots/`)
- `11-ex3-student-list.png` – student list after add, edit and delete
- `12-ex3-edit-student.png` – edit page
- `13-ex3-containers.png` – containers, ports and web logs
- `14-ex3-persistence.png` – records after restart

---

## Homework 5: Containerize a Python Machine Learning Application

**Application:** Student Performance Prediction.

**Features:** study hours per week, attendance (%) and previous exam score.
**Model:** Linear Regression from Scikit-learn, trained on 300 generated samples (80/20 train-test split). Mean Absolute Error on the test set is **1.94**.

**Files** (`homework5/`)
- `train_model.py` – creates the data, trains the model and saves it as `model.pkl`
- `app.py` – Flask app with a web form (`/predict`) and a JSON API (`/api/predict`)
- `templates/index.html` – simple form page
- `requirements.txt` – Flask, scikit-learn, numpy, joblib
- `Dockerfile` – `python:3.12-slim`, installs requirements, runs `python app.py` on port 5000

**How to run**

```bash
cd homework5
docker build -t student-performance-ml:1.0 .
docker run --rm -v "$PWD:/app" -w /app student-performance-ml:1.0 python train_model.py
docker build -t student-performance-ml:1.0 .
docker run -d --name ml-app -p 5000:5000 student-performance-ml:1.0
```

Open http://localhost:5000.

**Test results**

| study_hours | attendance | previous_score | predicted_score |
| --- | --- | --- | --- |
| 5 | 85 | 70 | 67.46 |
| 2 | 60 | 50 | 45.69 |
| 8 | 95 | 85 | 82.29 |
| 3 | 75 | 55 | 54.52 |

The last row was tested again after `docker stop` and `docker start`.

**Screenshots** (`homework5/screenshots/`)
- `15-hw5-ml-home.png` – web form
- `19-hw5-prediction-result.png` – prediction result in the browser (82.29)
- `18-hw5-training.png` – model training output
- `16-hw5-prediction-test.png` – API and form tests with curl
- `17-hw5-logs-restart.png` – container logs, stop/start and prediction after restart

---

## Homework 6: Multi-Container Application Using Docker Compose

**Application:** Online Book Management System.

**Architecture**

| Container | Image | Role |
| --- | --- | --- |
| `book-frontend` | `nginx:alpine` (built from `frontend/Dockerfile`) | Serves the HTML/CSS/JS interface and forwards `/api/` requests to `backend:5000` |
| `book-backend` | `python:3.12-slim` + Flask + PyMySQL | REST API for books (GET, POST, PUT, DELETE) and `/api/health` |
| `book-db` | `mysql:8.0` | Stores the books table (`db/init.sql` adds 3 sample books) |

- **Network:** all three containers are in the same user-defined bridge network `book-network`, so they talk to each other by service name (`backend`, `db`).
- **Volume:** `book_db_data` keeps the database records.
- **Environment variables:** database host, port, name, user and password are passed to the backend from `docker-compose.yml`.
- **Ports:** frontend 8084 → 80, backend 8085 → 5000.

**How to run**

```bash
cd homework6
docker compose up -d --build
docker compose ps
```

Open http://localhost:8084.

**What was done**
- Built and started all three containers with Docker Compose.
- Checked communication: the browser only talks to the frontend (8084), Nginx forwards `/api/books` to the backend, and the backend reads/writes MySQL. `/api/health` returned `{"database":"connected","status":"ok"}`.
- Added two books, updated one and deleted one through the API. The final list has 4 books.
- Removed all containers with `docker compose down`, started them again with `docker compose up -d`, and the 4 books were still in the database (volume persistence).
- Viewed logs with `docker compose logs` and inspected containers with `docker compose ps`.

**Screenshots** (`homework6/screenshots/`)
- `20-hw6-book-app.png` – book management web interface
- `21-hw6-containers-logs.png` – containers, network and logs
- `23-hw6-api-test.png` – API tests (health, add, update, delete, list)
- `22-hw6-persistence.png` – `docker compose down` / `up -d` and data still in MySQL

---

## Notes

- Optional Exercise 4 (GitHub homepage) was not included.
- The database passwords in the `.env.example` and Compose files are simple demo passwords for local testing only.