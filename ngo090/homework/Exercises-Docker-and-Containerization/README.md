# Docker and Containerization Exercises

This repository contains the completed practical exercises for Docker and containerization.

## Project gallery

<table>
  <tr>
    <td align="center"><img src="01_portfolio/screenshoots/img2.png" alt="Personal portfolio" width="300"><br><sub>Exercise 1: Personal Portfolio</sub></td>
    <td align="center"><img src="02_wordpress/screenshoots/img2.png" alt="WordPress website" width="300"><br><sub>Exercise 2: WordPress Website</sub></td>
    <td align="center"><img src="03_web_app/screenshoots/img2.png" alt="Student management system" width="300"><br><sub>Exercise 3: Student Management</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="04_github_profile/profile.png" alt="GitHub profile" width="300"><br><sub>Exercise 4: GitHub Profile</sub></td>
    <td align="center"><img src="05_ml_app/screenshoots/img4.png" alt="Sentiment analysis" width="300"><br><sub>Exercise 5: Sentiment Analysis</sub></td>
    <td align="center"><img src="06_multi_container/screenshoots/img3.png" alt="Task management system" width="300"><br><sub>Exercise 6: Task Management</sub></td>
  </tr>
</table>

## Project overview

| Exercise | Project | Main technologies | Access |
|---|---|---|---|
| 1 | Personal Portfolio | HTML, CSS, JavaScript, Nginx, Docker | <http://localhost:8080> |
| 2 | WordPress Website | WordPress, MySQL, Docker Compose | <http://localhost:8081> |
| 3 | Student Management System | PHP, Apache, MySQL, Docker Compose | <http://localhost:8082> |
| 4 | GitHub Profile | GitHub profile README | https://github.com/thecrack243 |
| 5 | Sentiment Analysis | Python, Flask, scikit-learn, Docker | <http://localhost:5000> |
| 6 | Task Management System | HTML, CSS, JavaScript, Flask, MySQL, Docker Compose | <http://localhost:8083> |

## Folder structure

```text
Exercises-Docker-and-Containerization/
├── 01_portfolio/
├── 02_wordpress/
├── 03_web_app/
├── 05_ml_app/
├── 06_multi_container/
├── Answres_Exercises_week15.docx
└── README.md
```

Each exercise folder contains its own source code, Docker configuration, README, and screenshots where applicable.


## Exercise 1: Personal Portfolio

The portfolio website contains Home, About, Projects, and Contact sections. It is served by Nginx inside a Docker container.

Folder: [`01_portfolio`](./01_portfolio)

Main commands:

```powershell
cd 01_portfolio
docker build -f container/Dockerfile -t portfolio-site .
docker run -d --name portfolio-container -p 8080:80 portfolio-site
```

Website: <http://localhost:8080>

## Exercise 2: WordPress Website

This project uses separate WordPress and MySQL containers. Docker volumes preserve the WordPress files and database data.

Folder: [`02_wordpress`](./02_wordpress)

```powershell
cd 02_wordpress
docker compose up -d
docker compose ps
```

Website: <http://localhost:8081>

## Exercise 3: Student Management System

This PHP application uses Apache and MySQL containers. It supports adding, viewing, searching, updating, and deleting students.

Student IDs use the format `2026XX` and are not reused after deletion.

Folder: [`03_web_app`](./03_web_app)

```powershell
cd 03_web_app
docker compose up -d --build
docker compose ps
```

Website: <http://localhost:8082>

## Exercise 4: GitHub Profile

This optional exercise is completed through a GitHub profile README repository. The repository name must match the GitHub username exactly:

```text
username/username
```

Its `README.md` appears on the user’s GitHub profile page.

Link: https://github.com/thecrack243

## Exercise 5: Sentiment Analysis

This Python machine-learning application uses Flask and scikit-learn to classify text as positive or negative.

Folder: [`05_ml_app`](./05_ml_app)

```powershell
cd 05_ml_app
python app/train_model.py
docker build -f container/Dockerfile -t sentiment-app .
docker run -d --name sentiment-container -p 5000:5000 sentiment-app
```

Website: <http://localhost:5000>

## Exercise 6: Task Management System

This is a multi-container application with:

- Nginx frontend
- Flask backend REST API
- MySQL database
- Persistent Docker volume

The application supports creating, viewing, completing, and deleting tasks.

Folder: [`06_multi_container`](./06_multi_container)

```powershell
cd 06_multi_container
docker compose up -d --build
docker compose ps
```

Frontend: <http://localhost:8083>

Backend health check: <http://localhost:5001/api/health>

## Useful Docker commands

List running containers:

```powershell
docker ps
```

View images:

```powershell
docker images
```

View container logs:

```powershell
docker logs container-name
```

For Compose projects:

```powershell
docker compose ps
docker compose logs
docker compose stop
docker compose start
docker compose down
```

Avoid `docker compose down -v` unless you intentionally want to delete the project’s persistent database volume and stored data.

## Requirements

- Docker Desktop
- PowerShell or another terminal
- A web browser
- Python for training the machine-learning model in Exercise 5

## Screenshots

Screenshots for each exercise are stored in that exercise’s screenshot folder.
