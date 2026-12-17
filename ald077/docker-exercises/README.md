# Docker and Containerization - Practical Exercises

| Folder | Exercise | URL |
|---|---|---|
| ex1-portfolio | 1. Portfolio website (Nginx) | http://localhost:8081 |
| ex2-wordpress | 2. WordPress + MySQL | http://localhost:8082 |
| ex3-student-management | 3. PHP + MySQL CRUD | http://localhost:8083 |
| ex4-github-homepage | 4. Optional homepage | open index.html |
| hw5-ml-prediction | 5. Student Performance Prediction (Flask) | http://localhost:5000 |
| hw6-task-manager | 6. Task Manager: frontend, backend, database | http://localhost:8084 |

Start everything with `.\run-all.ps1`, or run each exercise as below.
The default database passwords are for local development only.

## Exercise 1
```
cd ex1-portfolio
docker build -t portfolio .
docker run -d --name portfolio -p 8081:80 portfolio
docker ps
docker stop portfolio
docker rm portfolio
docker build -t portfolio .
docker run -d --name portfolio -p 8081:80 portfolio
```

## Exercise 2
```
cd ex2-wordpress
docker compose up -d
docker compose ps
docker compose logs wordpress
```
Open http://localhost:8082, finish the installation wizard, then add three pages (Home, About, Contact) from Pages > Add New.
A successful wizard confirms that WordPress can reach MySQL.
Persistence check: `docker compose down` then `docker compose up -d`. The pages remain (do not add `-v`, which deletes the volumes).

## Exercise 3
```
cd ex3-student-management
docker compose up -d --build
docker compose ps
docker compose logs app
```
Add several students, edit one, delete one, then run `docker compose restart` and reload the page. The app reaches the database through the service name `db`.

## Homework 5
The model is a linear regression trained on a **synthetic** dataset (`train.py`) from study hours, attendance, previous score and sleep hours.
```
cd hw5-ml-prediction
docker build -t student-predictor .
docker run -d --name student-predictor -p 5000:5000 student-predictor
Invoke-RestMethod http://localhost:5000/predict -Method Post -ContentType 'application/json' -Body '{"study_hours":5,"attendance":85,"previous_score":70,"sleep_hours":7}'
docker logs student-predictor
docker stop student-predictor
docker start student-predictor
```

## Homework 6
Architecture: browser -> frontend (Nginx) -> backend (Flask REST API) -> MySQL.
The database is on a network the frontend cannot reach.
```
cd hw6-task-manager
docker compose up -d --build
docker compose ps
docker compose logs backend
Invoke-RestMethod http://localhost:8084/api/health
docker compose down
docker compose up -d
```
Tasks added before `down` are still listed afterwards.
