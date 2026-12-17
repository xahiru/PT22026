# Professional Training, Week 15: Docker Exercises 1 to 3

Run each exercise from inside its own folder. Each uses a different host port, so they do not clash.

| Exercise | Folder | URL |
|---|---|---|
| 1. Portfolio (Nginx) | `ex1-portfolio` | http://localhost:8080 |
| 2. Ghost + MySQL | `ex2-ghost` | http://localhost:8081 |
| 3. Student Management | `ex3-student-management` | http://localhost:8082 |

Before you start, check Docker works: `docker --version` and `docker compose version`.

---

## Exercise 1: Portfolio website

```bash
cd ex1-portfolio

# Build the image and run the container (host 8080 -> container 80)
docker build -t my-portfolio .
docker run -d --name portfolio -p 8080:80 my-portfolio

# List running containers
docker ps

# Open http://localhost:8080 in your browser

# Stop and remove the container
docker stop portfolio
docker rm portfolio

# Rebuild and restart
docker build -t my-portfolio .
docker run -d --name portfolio -p 8080:80 my-portfolio
```

Before building, replace "Your Name" in `index.html` with your real name and edit the About and Projects text.

Screenshots to take:
1. `docker build` finishing successfully
2. `docker ps` showing the running container with `0.0.0.0:8080->80/tcp`
3. The website in the browser (Home, About, Projects, Contact visible)
4. `docker stop` / `docker rm` and then `docker ps -a` showing it is gone
5. `docker ps` after the rebuild and restart

---

## Exercise 2: Ghost (publishing site) with Docker Compose

```bash
cd ex2-ghost

# Start
docker compose up -d

# Inspect
docker compose ps
docker ps
docker inspect ghost_site
docker compose logs db
docker compose logs ghost

# Open http://localhost:8081/ghost and create the admin account (use fake details).
# Then create 3 pages (Home info, About, Contact) under Pages > New page.
# Add them to the menu: Settings > Navigation.

# Verify Ghost can connect to MySQL
docker compose exec ghost getent hosts db
docker compose exec db mysql -ughostuser -pghostpassword ghostdb -e "SHOW TABLES;"

# Stop and restart, then check the data is still there
docker compose stop
docker compose start
docker compose down
docker compose up -d
docker volume ls
```

Do NOT use `docker compose down -v` during the check: `-v` deletes the volumes and your data.

---

## Exercise 3: Student Management System (PHP + MySQL)

```bash
cd ex3-student-management

# Build and start both containers
docker compose up -d --build

# Check
docker compose ps
docker compose logs web
docker compose logs db

# Open http://localhost:8082 and add several students.

# Verify the PHP app can reach MySQL (using the service name "db")
docker compose exec web php -r 'new PDO("mysql:host=db;dbname=students_db","student_user","student_pass"); echo "Connected to MySQL via service name db\n";'
docker compose exec db mysql -ustudent_user -pstudent_pass students_db -e "SELECT * FROM students;"

# Restart and check the records remain
docker compose down
docker compose up -d
# Reload http://localhost:8082: records are still there (stored in the mysql_data volume).
```

Notes:
- The database table is created automatically the first time the database starts, from `db/init.sql`.
- If you change `init.sql` later, it will not rerun on an existing volume. To start fresh, run `docker compose down -v`.
- The first start can take 20 to 40 seconds while MySQL initializes. The web container waits for it.

Screenshots to take:
1. `docker compose up -d --build` finishing
2. `docker compose ps` with `sms_web` and `sms_mysql` running
3. The student list page with several records
4. Add, edit, and delete in use (for example the edit form and the "Student deleted." message)
5. The "Connected to MySQL" command output and the `SELECT * FROM students;` result
6. The student list again after `docker compose down` and `up -d`

---

## Submission (from the General Submission Requirements)

1. Put these three folders in your personal homework folder in your fork of https://github.com/xahiru/PT22026/
2. `git add . && git commit -m "Week 15 Docker exercises 1-3" && git push`
3. Open a pull request on the instructor's repo.
4. Put your screenshots in a `screenshots/` folder inside each exercise folder.
