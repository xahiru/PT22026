# Week 15: Docker and Containerization

Driouach Wardiya, 20243120064

| Folder | What it is | Address |
|---|---|---|
| `exercise1` | Portfolio website on Nginx | http://localhost:8080 |
| `exercise2` | WordPress and MySQL | http://localhost:8081 |
| `exercise3` | Student Management System (PHP and MySQL) | http://localhost:8082 |
| `exercise4` | Text for my GitHub profile page | |
| `homework5` | Student Performance Prediction (scikit-learn and Flask) | http://localhost:8083 |
| `homework6` | Task Management System (Nginx, Flask and MySQL) | http://localhost:8084 |

## Run everything

Start Docker Desktop, then:

```
python run_all.py
```

## Run one by hand

Exercise 1:

```
cd exercise1
docker build -t portfolio .
docker run -d --name my-portfolio -p 8080:80 portfolio
```

Homework 5:

```
cd homework5
docker build -t student-prediction .
docker run -d --name student-prediction -p 8083:5000 student-prediction
docker logs student-prediction
```

Exercise 2, Exercise 3 and Homework 6 (run inside the folder):

```
docker compose up -d --build
docker compose ps
docker compose logs
docker compose down
```

In Exercise 2, `docker compose run --rm setup` installs WordPress and creates four pages.

`docker compose down` removes the containers but keeps the volumes, so the data stays. Adding `-v` deletes the data too.

## Notes

- The passwords in the Compose files are test values for a local computer. To change them, copy `.env.example` to `.env`.
- The Homework 5 model was trained on synthetic data made by `train_model.py`. On 200 test rows its mean absolute error was 4.01 points and its R2 score was 0.865.
