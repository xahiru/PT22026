# Week 15 - Docker and Containerization

**Student:** Mhania Hatim (ID: 20243120016)  
**Course:** Professional Training - Intermediate Level, Week 15  
**Instructor:** Ahmed Zahir, School of Software Engineering, Yunnan University  
**GitHub:** [HATI2-oss](https://github.com/HATI2-oss)  
**Pull request:** [#211](https://github.com/xahiru/PT22026/pull/211) against [xahiru/PT22026](https://github.com/xahiru/PT22026)

This folder contains my complete Week 15 submission: the three practical exercises, both
homework tasks, and the optional GitHub homepage exercise. Every project has its own
README with setup instructions, verification steps and screenshots.

![Exercise 1 portfolio home page](exercise1-portfolio/screenshots/04-home.png)

## Deliverables

| Task | Application | Stack | Default URL | Folder |
|---|---|---|---|---|
| Exercise 1 | Personal portfolio website | HTML, CSS, JS, Nginx, Docker | <http://localhost:8080> | [exercise1-portfolio](exercise1-portfolio) |
| Exercise 2 | WordPress + MySQL site | WordPress 6.8, MySQL 8.0, Docker Compose | <http://localhost:8081> | [exercise2-wordpress](exercise2-wordpress) |
| Exercise 3 | Student Management System | PHP 8.2/Apache, MySQL 8.0, Docker Compose | <http://localhost:8082> | [exercise3-student-management](exercise3-student-management) |
| Homework 5 | Student Performance Predictor | Python, Flask, scikit-learn, Gunicorn, Docker | <http://localhost:5001> | [homework5-ml-app](homework5-ml-app) |
| Homework 6 | Student Course Registration System | Nginx, Flask, MySQL 8.0, Docker Compose | <http://localhost:8083> | [homework6-multi-container](homework6-multi-container) |
| Optional Exercise 4 | GitHub profile homepage | GitHub profile README, SVG banner | <https://github.com/HATI2-oss> | [optional-exercise4-github-homepage](optional-exercise4-github-homepage) |

## Quick start

Run each project from its own folder. Docker Desktop with Docker Compose v2 is required.

### Exercise 1 - Personal portfolio

```bash
cd exercise1-portfolio
docker build -t mha016-portfolio:1.0 .
docker run -d --name portfolio -p 8080:80 mha016-portfolio:1.0
docker ps --filter "name=portfolio"
# open http://localhost:8080
```

### Exercise 2 - WordPress + MySQL

```bash
cd exercise2-wordpress
docker compose up -d
bash setup-wordpress.sh        # installs WordPress and creates Home, About, Projects, Contact
# open http://localhost:8081 (admin: http://localhost:8081/wp-admin/, mhania / MhaniaWp!2026)
```

### Exercise 3 - Student Management System

```bash
cd exercise3-student-management
docker compose up -d --build
# open http://localhost:8082
```

### Homework 5 - Student Performance Predictor

```bash
cd homework5-ml-app
docker build -t mha016-ml-app:1.0 .
docker run -d --name ml-app -p 5001:5000 mha016-ml-app:1.0
# open http://localhost:5001
```

### Homework 6 - Student Course Registration System

```bash
cd homework6-multi-container
docker compose up -d --build
# open http://localhost:8083
```

## Verification completed

All deliverables were built and run locally with Docker 29.10.1 / Docker Desktop on 16
December 2026. The main checks were:

| Task | What was verified |
|---|---|
| Exercise 1 | Image built, container served the portfolio over port 8080, then stopped, removed, rebuilt and restarted. |
| Exercise 2 | WordPress and MySQL containers healthy; WordPress installed with four pages; MySQL tables verified; `docker compose down` + `up` preserved all pages. |
| Exercise 3 | Student added, updated and deleted through the PHP UI; MySQL query confirmed the records; both containers restarted and the new student remained. |
| Homework 5 | Model trained (`R² = 0.859` on the test split); image built; container healthy; browser and `POST /api/predict` returned a prediction; logs inspected; container stopped and restarted. |
| Homework 6 | Three healthy containers; API tested through the Nginx proxy; student, course and registration added; duplicate registration rejected with HTTP 409; network inspected; full `down`/`up` preserved the new registration. |
| Optional Exercise 4 | Public GitHub profile repository `HATI2-oss/HATI2-oss` created; banner and profile README published. |

## Ports used

| Port | Project |
|---|---|
| 8080 | Exercise 1 portfolio |
| 8081 | Exercise 2 WordPress |
| 8082 | Exercise 3 Student Management System |
| 5001 | Homework 5 Flask ML app (container port 5000) |
| 8083 | Homework 6 frontend |

## Folder structure

```
week15/
├── README.md
├── exercise1-portfolio/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── site/
│   ├── screenshots/
│   └── README.md
├── exercise2-wordpress/
│   ├── docker-compose.yml
│   ├── .env.example
│   ├── setup-wordpress.sh
│   ├── screenshots/
│   └── README.md
├── exercise3-student-management/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── .env.example
│   ├── src/
│   ├── db/init.sql
│   ├── screenshots/
│   └── README.md
├── homework5-ml-app/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py
│   ├── train.py
│   ├── generate_data.py
│   ├── data/
│   ├── model/
│   ├── templates/
│   ├── static/
│   ├── screenshots/
│   └── README.md
├── homework6-multi-container/
│   ├── docker-compose.yml
│   ├── .env.example
│   ├── frontend/
│   ├── backend/
│   ├── db/init.sql
│   ├── screenshots/
│   └── README.md
└── optional-exercise4-github-homepage/
    ├── README.md
    ├── profile-README.md
    ├── banner.svg
    └── screenshots/
```

## Screenshots and evidence

Each project's `README.md` lists and displays its screenshots. The screenshots were
captured from the actual running containers and browser sessions. Terminal evidence
images show the real captured PowerShell output rendered in a clean terminal-style layout
for readability; they are not mock-ups.

The screenshots include:

- Running containers (`docker ps` / `docker compose ps`)
- Website and application pages served from the containers
- CRUD operations in Exercise 3
- WordPress pages, the WordPress admin Pages list and MySQL tables
- Homework 5's browser prediction, API response, container logs and model metrics
- Homework 6's dashboard, students, courses, registrations, logs, network inspection,
  API tests and data after restart

## Notes

- `.env` files are not committed. The example files document the values, and the Compose
  files include defaults so all projects work out of the box.
- The WordPress and Exercise 3/Homework 6 database credentials in the examples are for
  local classroom use only.
- The Exercise 2 setup script requires Bash (Git Bash on Windows). The other projects only
  need Docker Desktop.
- All five source folders were submitted from this student folder and can be run
  independently.
