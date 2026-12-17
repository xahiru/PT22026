# Exercises 1, 2, 3 and Homework 5 - gaa075

**Gaara Qusai · gaa075**
Professional Training · Yunnan University

Run each command from the indicated directory with Docker Engine and Compose v2 or later. Ports bind to the local machine. Database passwords and the WordPress login are disposable classroom defaults. Override DB_NAME, DB_USER, DB_PASSWORD and ADMIN_PASSWORD before first launch for your own installation.

| Assignment | Directory | Browser |
| --- | --- | --- |
| Exercise 1 | [Portfolio](portfolio) | [localhost:8081](http://localhost:8081) |
| Exercise 2 | [Campus Notes](wordpress) | [localhost:8082](http://localhost:8082) |
| Exercise 3 | [Student directory](students) | [localhost:8083](http://localhost:8083) |
| Homework 5 | [Study forecast](predict) | [localhost:8085](http://localhost:8085) |

## Exercise 1 · Portfolio

In `portfolio`, serve the HTML, CSS and JavaScript with Nginx. Open the page, follow the section links and inspect the project cards.

```sh
docker build -t portfolio .
docker run -d --name portfolio -p 127.0.0.1:8081:80 portfolio
docker ps
docker stop portfolio
docker rm portfolio
docker build -t portfolio .
docker run -d --name portfolio -p 127.0.0.1:8081:80 portfolio
```

![Portfolio with three projects](screenshots/portfolio.png)

## Compose workflow for exercises 2–3

Run this sequence separately in `wordpress` and `students`. Add or inspect data in the browser before stopping. Refresh after startup and compare the records. The named volumes remain attached across container recreation. Avoid the volume removal option if keeping data.

```sh
docker compose up -d --build
docker compose ps -a
docker compose logs --tail 20
docker compose stop
docker compose start
docker compose down
docker compose up -d
docker compose ps
```

### Exercise 2 · Campus Notes

The WordPress and MySQL containers use separate volumes for site files and database records. The one-time WP-CLI service installs the site and creates three pages. Wait for `docker compose logs setup` to show completion. Exit code 0 is expected. Sign in at [/wp-admin](http://localhost:8082/wp-admin) with editor075 and the configured ADMIN_PASSWORD (default local_admin_demo).

[Home](screenshots/home.png) · [Workshops](screenshots/workshops.png) · [About](screenshots/about.png)

![Campus Notes homepage](screenshots/home.png)

### Exercise 3 · Student directory

The Apache container connects to MySQL at host `db` through PDO. Add a name and course, edit one enrollment, delete a test record and check the remaining three after recreating both services.

[Edit form](screenshots/edit.png)

![Saved enrollments](screenshots/students.png)

## Homework 5 · Study forecast

In `predict`, the build trains a scikit-learn linear regression on 12 synthetic examples. The [trained model](predict/model.json) stores the intercept and weights in study-hours and attendance order. Flask computes the weighted sum plus intercept and limits the result to 0–100. This small example has no validated accuracy for real students.

```sh
docker build -t predict .
docker run -d --name predict -p 127.0.0.1:8085:5000 predict
docker logs predict
docker stop predict
docker start predict
```

At 85% attendance the estimate increased from 71.9 to 81.3 when the study time changed from 4 to 6 hours across a container restart.

![Prediction after restarting Flask](screenshots/forecast.png)

## Verification

[Browser checks](verify.cjs) use Playwright and Chrome on a fresh Linux Docker host. Use an empty test environment with unused ports, image names, containers and volumes. Run `npm install --no-save playwright` and `node verify.cjs` in this directory. The script leaves the applications running. The container image below displays the command output captured during the run.

![Running Docker containers](screenshots/containers.png)
