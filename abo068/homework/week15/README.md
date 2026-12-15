# Week 15 — Docker & Containerization Homework

**Student:** Ossama Abouaazza · **Student ID:** 20243120068  
**Course:** Professional Training — Intermediate Level  
**Instructor:** Ahmed Zahir · School of Software Engineering, Yunnan University  
**Date:** 16 December 2026

This folder contains the complete required Week 15 submission pack: Exercises 1–3, Homework 5, Homework 6, the written report, source code, Dockerfiles, Compose configurations, screenshots and persistence evidence.

> **Status:** Complete and tested locally. Nothing has been committed, pushed or opened as a pull request.

## Start here

- **Report (PDF):** [`report/Week15_Docker_Homework_Report.pdf`](report/Week15_Docker_Homework_Report.pdf)
- **Report (editable DOCX):** [`report/Week15_Docker_Homework_Report.docx`](report/Week15_Docker_Homework_Report.docx)
- **Screenshot set:** [`screenshots/`](screenshots/)
- **Raw container/verification logs:** [`evidence/`](evidence/)

## What is included

| # | Project | Folder | Stack | Local URL |
| --- | --- | --- | --- | --- |
| 1 | Portfolio Website | `Exercise-1-Portfolio-Website/` | HTML, CSS, JavaScript, Nginx | <http://localhost:8081> |
| 2 | WordPress + MySQL | `Exercise-2-WordPress-Compose/` | WordPress, MySQL, Docker Compose | <http://localhost:8082> |
| 3 | Student Management System | `Exercise-3-Student-Management/` | PHP 8.3, Apache, MySQL, PDO | <http://localhost:8083> |
| 5 | Student Performance Prediction | `Homework-5-ML-Prediction/` | Python, Flask, scikit-learn, Gunicorn | <http://localhost:8084> |
| 6 | Online Book Management System | `Homework-6-Book-Management/` | Nginx, Flask REST API, MySQL, Compose | <http://localhost:8085> |

Each project folder has its own `README.md` with build, run, test and stop/restart commands.

## Run it again

Each project is independent. Start from the project directory:

```powershell
# Exercise 1
docker build -t abo068/portfolio:week15 .
docker run -d --name portfolio-week15 -p 8081:80 abo068/portfolio:week15

# Exercise 2 (run the setup script once)
docker compose up -d
bash setup-wordpress.sh

# Exercise 3
docker compose up -d --build

# Homework 5
docker build -t abo068/student-performance:week15 .
docker run -d --name ml-predictor-week15 -p 8084:5000 abo068/student-performance:week15

# Homework 6
docker compose up -d --build
```

On Windows, run the WordPress setup script from **Git Bash**.

### WordPress demo login

| Item | Value |
| --- | --- |
| Admin URL | <http://localhost:8082/wp-admin/> |
| Username | `ossama` |
| Password | `Week15!WordPress` |
| Email | `oussamaabouaazza@gmail.com` |

These are local demo credentials. Copy each `.env.example` to `.env` and change the passwords for any real deployment. `.env` files are excluded by the projects' `.gitignore` files; the Compose files contain matching local defaults.

## Verification summary

- **9 project containers** were healthy at the final check — see [`screenshots/terminal/all.png`](screenshots/terminal/all.png).
- **11 automated tests passed:** 7 for the ML Flask app and 4 for the book backend.
- **Browser flows tested:** student add/edit/delete/search; book add/edit/delete/search/filter; WordPress page navigation; portfolio sections and responsive layout.
- **Persistence verified:**
  - WordPress: `docker compose down` → `up -d`, then all 4 pages and 12 WordPress tables were still present.
  - Student Management: 7 records remained after a rebuild and restart, including the newly added Nora Tan record.
  - Book Management: 9 titles / 30 copies / 20 available remained after `down` → `up`, including the newly added *The Art of Forecasting*.
  - ML app: the saved model remained in the image and continued to serve predictions after stop/start.

## Screenshot folders

| Folder | Contents |
| --- | --- |
| `screenshots/exercise1/` | Desktop home, About, Projects, Contact, and mobile portfolio |
| `screenshots/exercise2/` | WordPress Home, About, Projects, Contact and admin Pages list |
| `screenshots/exercise3/` | Student directory, add form and search result |
| `screenshots/homework5/` | Predictor default view, high-score view and full-page capture |
| `screenshots/homework6/` | Home, catalog, add dialog, search, filter, edit dialog, full-page and mobile |
| `screenshots/terminal/` | Real Windows Terminal captures of container, API and database checks |

## Notes

- **Optional Exercise 4** (GitHub profile homepage) is not included. It is marked optional in the brief and would require publishing to a GitHub account.
- The portfolio website and the WordPress site use local assets only. The portfolio form is a front-end demonstration; this is stated on the page.
- Homework 5 uses **synthetic** student data for reproducibility and privacy. Its metrics describe that synthetic test set, not real students.
- The Student Management and Book Management demo records are fictional or selected book metadata for a classroom demo.

## Repository placement

The pack is ready to be copied into the student folder:

```text
abo068/
└── homework/
    └── week15/
        ├── README.md
        ├── Exercise-1-Portfolio-Website/
        ├── Exercise-2-WordPress-Compose/
        ├── Exercise-3-Student-Management/
        ├── Homework-5-ML-Prediction/
        ├── Homework-6-Book-Management/
        ├── screenshots/
        ├── evidence/
        └── report/
```

No Git commit, push or pull request has been performed from this session.
