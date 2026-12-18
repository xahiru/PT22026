# Exercise 2 - Deploy WordPress Using Docker Compose

WordPress and MySQL in two separate containers on one Compose network, with two persistent volumes.

| Service | Image | Role | Volume | Host port |
|---|---|---|---|---|
| `wordpress` | `wordpress:6.7-apache` | Website | `wp_data` -> `/var/www/html` | 8082 -> 80 |
| `db` | `mysql:8.0` | Database | `db_data` -> `/var/lib/mysql` | none (internal only) |

WordPress reaches MySQL at host `db:3306` through environment variables. Passwords are in `.env` (not committed); `.env.example` shows the variables.

## Requirements checklist
- [x] Project directory for the WordPress application
- [x] `docker-compose.yml`
- [x] Two services: WordPress and MySQL
- [x] Environment variables for database connectivity
- [x] Persistent volumes for website content and database records
- [x] Port mapping to reach WordPress in a browser
- [x] Application started with Docker Compose
- [x] WordPress installed, site with at least three pages created

## How to run (PowerShell, from this folder)
```
copy .env.example .env        # then edit .env and set your own passwords
docker compose up -d
docker compose ps
```
Open http://localhost:8082 and complete the WordPress installation.

## Tasks
```
docker compose stop                 # stop (containers stay)
docker compose start                # start again
docker compose ps                   # status and ports
docker inspect ex2-wordpress --format "{{json .Mounts}}"   # volumes only (a plain inspect prints the DB password!)
docker volume ls                    # the two volumes
# WordPress <-> MySQL connectivity: lists the WordPress tables from inside the db container
"SHOW TABLES;" | docker compose exec -T db sh -c 'mysql -u$MYSQL_USER -p$MYSQL_PASSWORD $MYSQL_DATABASE'
# Persistence test (no -v!):
docker compose down
docker compose up -d
```
`docker compose down -v` would also delete the volumes and all data. Do not use it for the persistence test.

## Notes
- Pretty permalinks are not enabled, so pages are opened as `http://localhost:8082/?page_id=N`.
- Pages created: About Me, Docker Notes, Contact.
- Never screenshot a plain `docker inspect`: the `Env` section contains `WORDPRESS_DB_PASSWORD`.

## Backup (optional)
```
docker compose exec db sh -c 'mysqldump -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" --result-file=/tmp/wp.sql'
docker cp ex2-mysql:/tmp/wp.sql backup/wordpress-backup.sql
```

## Screenshots (in `screenshots/`)
| File | Shows |
|---|---|
| `ex2-01-compose-up.png` | `docker compose up -d` and `docker compose ps` |
| `ex2-02-wp-install.png` | WordPress install screen (proves DB connection works) |
| `ex2-03-pages-list.png` | WordPress admin Pages list with 3+ pages |
| `ex2-04-site-page.png` | One page open on the site (URL visible) |
| `ex2-05-inspect-volumes.png` | `docker inspect` (Mounts) and `docker volume ls` |
| `ex2-06-db-tables.png` | `SHOW TABLES` output from MySQL |
| `ex2-07-stop-start.png` | `docker compose stop` / `start` |
| `ex2-08-down-up.png` | `docker compose down` then `up -d` |
| `ex2-09-data-preserved.png` | Pages still there after restart |
